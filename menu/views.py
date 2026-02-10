from django.shortcuts import render
from .models import MenuItem

# NOTE: For this project use FBV's (Function Based Views) not CBV's (Class Based Views)

def index(request):
    return render(request, "menu/index.html")


def menu_list(request):

    # Display a list of available menu items to the customer.
    
    items = MenuItem.objects.filter(available=True)
    return render(request, "menu/menu_list.html", {"items": items})

def menu_full(request):
    """Display a list of available menu items to the customer with basket sidebar."""
    
    # Get available menu items
    items = MenuItem.objects.filter(available=True)
    
    # Get basket from session
    basket = request.session.get('basket', {'items': {}})
    
    # Prepare basket data for template
    basket_items = []
    basket_total = 0
    
    for item_id, item_data in basket['items'].items():
        try:
            menu_item = MenuItem.objects.get(id=item_id)
            quantity = item_data['qty']
            subtotal = menu_item.price * quantity
            
            basket_items.append({
                'menu_item': menu_item,
                'quantity': quantity,
                'subtotal': subtotal
            })
            
            basket_total += subtotal
        except MenuItem.DoesNotExist:
            # Handle invalid menu item IDs gracefully
            continue
    
    context = {
        'items': items,
        'basket_items': basket_items,
        'basket_total': basket_total,
    }
    
    return render(request, "menu/menu_full.html", context)