from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.contrib.admin.views.decorators import staff_member_required
from django.utils import timezone
from django.conf import settings
from menu.services.menu.basket import Basket
from menu.models import MenuItem, Ingredient
from .models import Order, OrderItem
from alerts.models import Alert, WaiterCall, Waiter, Table, TableAssignment
from crm.models import Customer
from pos.models import Payment
from decimal import Decimal
import stripe

stripe.api_key = settings.STRIPE_SECRET_KEY


def checkout(request):
    basket = Basket(request)
    basket_items = basket.get_items()

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        table = request.POST.get('table', '').strip()
        service_type = request.POST.get('service_type', 'PICKUP')
        payment_method = request.POST.get('payment_method', 'online')

        context_defaults = {
            'basket_items': basket_items,
            'basket_total': basket.get_total(),
            'name_value': name,
            'email_value': email,
            'phone_value': phone,
            'table_value': table,
            'service_type_value': service_type,
            'payment_method_value': payment_method,
        }

        if not name:
            return render(request, 'orders/checkout.html', {
                **context_defaults,
                'error': 'Please provide your name.'
            })

        if service_type == 'TABLE' and not table:
            return render(request, 'orders/checkout.html', {
                **context_defaults,
                'error': 'Please provide table number.',
            })

        if payment_method == 'table' and service_type != 'TABLE':
            return render(request, 'orders/checkout.html', {
                **context_defaults,
                'error': 'Pay at table is only available for table service.',
            })

        if not basket_items:
            return redirect('menu:menu_full')

        if service_type == 'PICKUP':
            table = None

        # --- CRM: link or create a customer record if they gave contact info ---
        customer = None
        if email:
            customer, created = Customer.objects.get_or_create(
                email=email,
                defaults={'name': name, 'phone': phone}
            )
            if not created:
                # keep their record fresh with the latest details
                customer.name = name or customer.name
                customer.phone = phone or customer.phone
                customer.save(update_fields=['name', 'phone'])

        # Order always starts unpaid — 'online' orders get flipped to paid
        # only after Stripe confirms the payment (see payment_complete below).
        order = Order.objects.create(
            name=name,
            customer=customer,
            table=table,
            service_type=service_type,
            paid=False,
        )

        for item in basket_items:
            OrderItem.objects.create(
                order=order,
                menu_item=item['menu_item'],
                quantity=item['quantity'],
                price=item['menu_item'].price
            )

        basket.clear()

        if payment_method == 'online':
            # Hand off to Stripe for real payment collection (card / Apple Pay / Google Pay)
            return redirect('orders:stripe_payment_page', order_id=order.id)

        # 'table' — no payment collected yet; staff marks it paid later via mark_order_paid()
        return redirect('orders:order_success', order_id=order.id)

    return render(request, 'orders/checkout.html', {
        'basket_items': basket_items,
        'basket_total': basket.get_total(),
    })


def _order_total(order):
    """Sum of an order's line items, as a Decimal."""
    return sum(
        (item.price * item.quantity for item in order.items.all()),
        Decimal('0.00')
    )


def stripe_payment_page(request, order_id):
    """
    Renders the Stripe Elements payment form for a given unpaid order.
    This is where the Apple Pay / Google Pay button actually appears —
    Stripe detects wallet eligibility automatically based on the browser
    and (for Apple Pay) domain verification.
    """
    order = get_object_or_404(Order, id=order_id)

    if order.paid:
        return redirect('orders:order_success', order_id=order.id)

    total = _order_total(order)
    amount_in_pence = int(total * 100)

    if amount_in_pence <= 0:
        messages.error(request, 'Order total must be greater than zero.')
        return redirect('menu:menu_full')

    intent = stripe.PaymentIntent.create(
        amount=amount_in_pence,
        currency='gbp',
        automatic_payment_methods={'enabled': True},
        metadata={'order_id': str(order.id)},
    )

    return render(request, 'orders/payment.html', {
        'order': order,
        'total': total,
        'client_secret': intent.client_secret,
        'stripe_publishable_key': settings.STRIPE_PUBLISHABLE_KEY,
    })


def payment_complete(request, order_id):
    """
    Stripe redirects here after the customer completes (or abandons) payment.
    We NEVER trust the redirect alone — we re-verify the PaymentIntent status
    directly with Stripe's API before marking anything as paid.
    """
    order = get_object_or_404(Order, id=order_id)
    payment_intent_id = request.GET.get('payment_intent')

    if not payment_intent_id:
        messages.error(request, 'Missing payment reference.')
        return redirect('orders:stripe_payment_page', order_id=order.id)

    intent = stripe.PaymentIntent.retrieve(payment_intent_id)

    if intent.status == 'succeeded' and not order.paid:
        total = _order_total(order)

        order.paid = True
        order.save(update_fields=['paid'])

        Payment.objects.create(
            order=order,
            method='STRIPE',
            amount_tendered=total,
            change_given=Decimal('0.00'),
            taken_by=None,
            stripe_payment_intent_id=intent.id,
        )

        if order.customer:
            order.customer.add_loyalty_points(total)

        return redirect('orders:order_success', order_id=order.id)

    if intent.status == 'succeeded' and order.paid:
        # Already processed (e.g. page refresh) — just show success again.
        return redirect('orders:order_success', order_id=order.id)

    messages.error(request, 'Payment was not completed. Please try again.')
    return redirect('orders:stripe_payment_page', order_id=order.id)


def order_success(request, order_id):
    """Display order confirmation page."""
    try:
        order = Order.objects.get(id=order_id)
    except Order.DoesNotExist:
        return redirect('menu:menu_full')

    # Save the order ID to session for the home page button
    request.session['last_order_id'] = order_id
    
    return render(request, 'orders/order_success.html', {
        'order': order,
        'order_items': order.items.all()
    })

def track_order(request):
    """Track orders - show dropdown to select customer, then show their orders."""
        
    # Get all unique customer combinations (name + table)
    customers = Order.objects.values('name', 'table').distinct().order_by('name', 'table')
    
    # Get selected customer from query params
    selected_name = request.GET.get('name', '')
    selected_table = request.GET.get('table', '')
    
    # Initialize variables
    customer_orders = []
    searched = False
    
    # If customer is selected, get their orders
    if selected_name:
        searched = True
        filters = {'name': selected_name}
        if selected_table and selected_table != 'None':
            filters['table'] = selected_table
        customer_orders = Order.objects.filter(
            **filters
        ).order_by('created_at').prefetch_related('items__menu_item')
    
    # Check if order is completed (for auto-refresh)
    auto_refresh = False
    if customer_orders:
        # Auto-refresh if ANY order is not completed
        auto_refresh = any(order.status not in ['SERVED', 'CANCELLED'] for order in customer_orders)
    
    return render(request, 'orders/order_track.html', {
        'customers': customers,
        'selected_name': selected_name,
        'selected_table': selected_table,
        'customer_orders': customer_orders,
        'searched': searched,
        'auto_refresh': auto_refresh,
    })
    
def modify_order(request, order_id):
    """Waiter can add items to existing order."""
    order = get_object_or_404(Order, id=order_id)
    
    # Only allow modifying orders that aren't served/cancelled
    if order.status in ['SERVED', 'CANCELLED']:
        messages.error(request, 'Cannot modify completed or cancelled orders.')
        return redirect('admin:orders_order_change', order.id)
    
    if request.method == 'POST':
        # Get item to add from form
        item_id = request.POST.get('menu_item_id')
        quantity = int(request.POST.get('quantity', 1))
        
        if item_id:
            menu_item = get_object_or_404(MenuItem, id=item_id)
            
            # Check if item already exists in order
            existing_item = OrderItem.objects.filter(
                order=order,
                menu_item=menu_item
            ).first()
            
            if existing_item:
                # Increase quantity
                existing_item.quantity += quantity
                existing_item.save()
                messages.success(request, f'Added {quantity} more {menu_item.name} to order')
            else:
                # Create new order item
                OrderItem.objects.create(
                    order=order,
                    menu_item=menu_item,
                    quantity=quantity,
                    price=menu_item.price
                )
                messages.success(request, f'Added {menu_item.name} to order')
            
            return redirect('orders:modify_order', order_id=order.id)
    
    # Get all available menu items
    menu_items = MenuItem.objects.filter(available=True).order_by('name')
    
    return render(request, 'orders/modify_order.html', {
        'order': order,
        'order_items': order.items.all(),
        'menu_items': menu_items,
    })


@staff_member_required
def manager_dashboard(request):
    """Unified manager dashboard: operations overview + employee/table management."""

    # --- table claim/release POST (for manager-waiters) ---
    try:
        current_waiter = Waiter.objects.get(user=request.user)
    except Waiter.DoesNotExist:
        current_waiter = None

    if request.method == "POST" and current_waiter:
        action = request.POST.get("action")
        table_id = request.POST.get("table_id")
        table = Table.objects.get(id=table_id)
        if action == "claim" and table.current_waiter is None:
            table.current_waiter = current_waiter
            table.save()
            if not TableAssignment.objects.filter(table=table, waiter=current_waiter, ended_at__isnull=True).exists():
                TableAssignment.objects.create(table=table, waiter=current_waiter)
        elif action == "release" and table.current_waiter == current_waiter:
            TableAssignment.objects.filter(
                table=table, waiter=current_waiter, ended_at__isnull=True
            ).update(ended_at=timezone.now())
            table.current_waiter = None
            table.save()
        return redirect("orders:manager_dashboard")

    # --- order status counts ---
    status_counts = {
        'requested': Order.objects.filter(status='REQUESTED').count(),
        'preparing': Order.objects.filter(status='PREPARING').count(),
        'ready': Order.objects.filter(status='READY').count(),
        'served': Order.objects.filter(status='SERVED').count(),
    }

    # --- active orders grouped by table ---
    active_orders = Order.objects.filter(
        status__in=['REQUESTED', 'PREPARING', 'READY']
    ).order_by('table', 'created_at')
    order_table_data = {}
    for order in active_orders:
        key = order.table if order.table else 'pickup'
        order_table_data.setdefault(key, []).append(order)
    total_active = sum(len(v) for v in order_table_data.values())

    # --- service requests & stock ---
    total_service_requests = Alert.objects.count() + WaiterCall.objects.filter(is_resolved=False).count()
    all_ingredients = Ingredient.objects.all().order_by('name')
    low_stock_items = [ing for ing in all_ingredients if ing.is_low_stock]
    total_low_stock = len(low_stock_items)

    # --- unpaid orders (e.g. "pay at table" orders still awaiting payment) ---
    unpaid_orders = Order.objects.filter(
        paid=False,
        status__in=['REQUESTED', 'PLACED', 'PREPARING', 'READY', 'SERVED']
    ).order_by('created_at')

    # --- waiter / employee data ---
    waiter_data = []
    for waiter in Waiter.objects.all():
        tables = Table.objects.filter(current_waiter=waiter)
        lifetime_tables = TableAssignment.objects.filter(waiter=waiter).values('table').distinct().count()
        table_numbers = [str(t.number) for t in tables]
        orders = Order.objects.filter(table__in=table_numbers)
        total_revenue = sum(
            sum(item.price * item.quantity for item in order.items.all())
            for order in orders
        )
        waiter_data.append({
            'username': waiter.user.username,
            'tables_count': tables.count(),
            'tables': table_numbers,
            'total_revenue': round(total_revenue, 2),
            'lifetime_tables': lifetime_tables,
        })

    # --- table state ---
    assigned_tables = Table.objects.filter(current_waiter__isnull=False).select_related('current_waiter__user')
    free_tables = Table.objects.filter(current_waiter__isnull=True)
    my_tables = Table.objects.filter(current_waiter=current_waiter) if current_waiter else []

    return render(request, 'orders/manager_dashboard.html', {
        'status_counts': status_counts,
        'order_table_data': order_table_data,
        'total_active': total_active,
        'total_service_requests': total_service_requests,
        'all_ingredients': all_ingredients,
        'low_stock_items': low_stock_items,
        'total_low_stock': total_low_stock,
        'waiter_data': waiter_data,
        'assigned_tables': assigned_tables,
        'free_tables': free_tables,
        'my_tables': my_tables,
        'current_waiter': current_waiter,
        'unpaid_orders': unpaid_orders,
    })

@staff_member_required
def mark_order_paid(request, order_id):
    """Staff marks a pay-at-table order as paid, creating the Payment record."""
    order = get_object_or_404(Order, id=order_id)

    if request.method == 'POST' and not order.paid:
        method = request.POST.get('method', 'CASH')
        total = sum(item.price * item.quantity for item in order.items.all())
        tendered = Decimal(request.POST.get('amount_tendered', str(total)) or str(total))

        Payment.objects.create(
            order=order,
            method=method,
            amount_tendered=tendered,
            change_given=max(tendered - total, Decimal('0.00')),
            taken_by=request.user,
        )
        order.paid = True
        order.save(update_fields=['paid'])

        if order.customer:
            order.customer.add_loyalty_points(total)

        messages.success(request, f'Order #{order.id} marked as paid.')

    return redirect('orders:manager_dashboard')