from django.shortcuts import render, redirect, get_object_or_404
from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse
from menu.services.menu.basket import Basket
from menu.models import MenuItem
from .models import Order, OrderItem


def checkout(request):
    """Display basket items and checkout form. Handle order creation on POST."""
    basket = Basket(request)
    basket_items = basket.get_items()
    
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        table = request.POST.get('table', '').strip()
        
        # Validate form input
        if not name or not table:
            return render(request, 'orders/checkout.html', {
                'basket_items': basket_items,
                'basket_total': basket.get_total(),
                'error': 'Please provide both name and table number.'
            })
        
        # Check if basket is empty
        if not basket_items:
            return redirect('menu:menu_full')
        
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
    """Track order status with visual progress indicator."""
    order = get_object_or_404(Order, id=order_id)
    
    return render(request, 'orders/order_track.html', {
        'order': order,
        'order_items': order.items.all(),
    })