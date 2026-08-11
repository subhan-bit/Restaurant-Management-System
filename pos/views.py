from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from shared.permissions import role_required
from django.contrib import messages
from menu.models import MenuItem
from orders.models import Order, OrderItem
from crm.models import Customer
from .models import Payment


@role_required('Cashier', 'Manager')
def pos_terminal(request):
    """Staff-facing till: pick items, optionally link a customer, take payment."""
    menu_items = MenuItem.objects.filter(available=True).order_by('name')
    customers = Customer.objects.order_by('name')

    cart = request.session.get('pos_cart', {})

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'add_item':
            item_id = request.POST.get('item_id')
            cart[item_id] = cart.get(item_id, 0) + 1
            request.session['pos_cart'] = cart
            request.session.modified = True
            return redirect('pos:terminal')

        if action == 'remove_item':
            item_id = request.POST.get('item_id')
            if item_id in cart:
                cart[item_id] -= 1
                if cart[item_id] <= 0:
                    del cart[item_id]
            request.session['pos_cart'] = cart
            request.session.modified = True
            return redirect('pos:terminal')

        if action == 'checkout':
            if not cart:
                messages.error(request, 'Cart is empty.')
                return redirect('pos:terminal')

            customer_id = request.POST.get('customer_id') or None
            service_type = request.POST.get('service_type', 'PICKUP')
            table = request.POST.get('table', '').strip() or None
            method = request.POST.get('method', 'CASH')
            tendered = Decimal(request.POST.get('amount_tendered', '0') or '0')

            customer = Customer.objects.filter(id=customer_id).first() if customer_id else None

            order = Order.objects.create(
                name=customer.name if customer else 'Walk-in',
                customer=customer,
                table=table,
                service_type=service_type,
                paid=True,
                status='PLACED',
            )

            total = Decimal('0.00')
            for item_id, qty in cart.items():
                menu_item = MenuItem.objects.get(id=item_id)
                OrderItem.objects.create(
                    order=order, menu_item=menu_item,
                    quantity=qty, price=menu_item.price
                )
                total += menu_item.price * qty

            change = (tendered - total) if method == 'CASH' else Decimal('0.00')
            Payment.objects.create(
                order=order, method=method,
                amount_tendered=tendered, change_given=max(change, Decimal('0.00')),
                taken_by=request.user,
            )

            if customer:
                customer.add_loyalty_points(total)

            request.session['pos_cart'] = {}
            request.session.modified = True
            messages.success(request, f'Order #{order.id} placed. Change due: £{max(change, Decimal("0.00"))}')
            return redirect('pos:receipt', order_id=order.id)

    cart_items = []
    running_total = Decimal('0.00')
    for item_id, qty in cart.items():
        menu_item = MenuItem.objects.get(id=item_id)
        subtotal = menu_item.price * qty
        running_total += subtotal
        cart_items.append({'menu_item': menu_item, 'qty': qty, 'subtotal': subtotal})

    return render(request, 'pos/terminal.html', {
        'menu_items': menu_items,
        'customers': customers,
        'cart_items': cart_items,
        'total': running_total,
    })


@role_required('Cashier', 'Manager')
def receipt(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request, 'pos/receipt.html', {
        'order': order,
        'items': order.items.all(),
        'payment': getattr(order, 'payment', None),
    })