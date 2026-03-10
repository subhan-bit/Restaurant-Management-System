from django.shortcuts import render, redirect, get_object_or_404
from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse
from menu.services.menu.basket import Basket
from menu.models import MenuItem
from .models import Order, OrderItem


def _mock_payment_approved(card_number, expiry_date, cvv, cardholder_name):
    """Basic mock payment terminal check for demo/testing purposes."""
    clean_card_number = ''.join(ch for ch in card_number if ch.isdigit())
    clean_expiry = expiry_date.replace(' ', '')
    clean_cvv = ''.join(ch for ch in cvv if ch.isdigit())

    if len(clean_card_number) != 16:
        return False, 'Card number must be 16 digits.'

    if len(clean_cvv) not in (3, 4):
        return False, 'CVV must be 3 or 4 digits.'

    if len(clean_expiry) != 5 or clean_expiry[2] != '/':
        return False, 'Expiry date must use MM/YY format.'

    month, year = clean_expiry.split('/')
    if not (month.isdigit() and year.isdigit()):
        return False, 'Expiry date must be numeric in MM/YY format.'

    month_value = int(month)
    if month_value < 1 or month_value > 12:
        return False, 'Expiry month must be between 01 and 12.'

    if not cardholder_name:
        return False, 'Cardholder name is required.'

    if clean_card_number.startswith('0'):
        return False, 'Payment declined by mock terminal. Use a different card.'

    return True, ''


def checkout(request):
    """Display basket items and checkout form. Handle order creation on POST."""
    basket = Basket(request)
    basket_items = basket.get_items()
    
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        table = request.POST.get('table', '').strip()
        cardholder_name = request.POST.get('cardholder_name', '').strip()
        card_number = request.POST.get('card_number', '').strip()
        expiry_date = request.POST.get('expiry_date', '').strip()
        cvv = request.POST.get('cvv', '').strip()
        
        # Validate form input
        if not name or not table:
            return render(request, 'orders/checkout.html', {
                'basket_items': basket_items,
                'basket_total': basket.get_total(),
                'error': 'Please provide both name and table number.'
            })

        if not all([cardholder_name, card_number, expiry_date, cvv]):
            return render(request, 'orders/checkout.html', {
                'basket_items': basket_items,
                'basket_total': basket.get_total(),
                'error': 'Please complete all payment details before confirming your order.',
                'name_value': name,
                'table_value': table,
                'cardholder_name_value': cardholder_name,
                'card_number_value': card_number,
                'expiry_date_value': expiry_date,
                'cvv_value': cvv,
            })
        
        # Check if basket is empty
        if not basket_items:
            return redirect('menu:menu_full')

        approved, payment_error = _mock_payment_approved(
            card_number=card_number,
            expiry_date=expiry_date,
            cvv=cvv,
            cardholder_name=cardholder_name,
        )

        if not approved:
            return render(request, 'orders/checkout.html', {
                'basket_items': basket_items,
                'basket_total': basket.get_total(),
                'error': payment_error,
                'name_value': name,
                'table_value': table,
                'cardholder_name_value': cardholder_name,
                'card_number_value': card_number,
                'expiry_date_value': expiry_date,
                'cvv_value': cvv,
            })
        
        # Create the Order
        order = Order.objects.create(
            name=name,
            table=table,
        )
        
        # Create OrderItem entries for each basket item
        for item in basket_items:
            OrderItem.objects.create(
                order=order,
                menu_item=item['menu_item'],
                quantity=item['quantity'],
                price=item['menu_item'].price
            )
        
        # Clear the basket
        basket.clear()
        
        return redirect('orders:order_success', order_id=order.id)
    
    return render(request, 'orders/checkout.html', {
        'basket_items': basket_items,
        'basket_total': basket.get_total(),
    })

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

def track_order(request, order_id):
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
    if selected_name and selected_table:
        searched = True
        customer_orders = Order.objects.filter(
            name=selected_name,
            table=selected_table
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
    