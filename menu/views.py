from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from .models import MenuItem
import json

# NOTE: For this project use FBV's (Function Based Views) not CBV's (Class Based Views)

def index(request):
    return render(request, "menu/index.html")


def menu_list(request):
    """Display a list of available menu items to the customer."""
    
    items = MenuItem.objects.filter(available=True)
    
    return render(request, "menu/menu_list.html", {"items": items})


def menu_full(request):
    """Display a list of available menu items to the customer with basket sidebar."""
    
    
    items = MenuItem.objects.filter(available=True)
    
    
    basket = request.session.get('basket', {'items': {}})
    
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
            
            continue
    
    context = {
        'items': items,
        'basket_items': basket_items,
        'basket_total': basket_total,
    }
    
    return render(request, "menu/menu_full.html", context)


@require_http_methods(["POST"])
def add_to_basket(request, item_id):
    """Add item to basket or increase quantity"""
    try:
        menu_item = MenuItem.objects.get(id=item_id, available=True)
        
        
        if 'basket' not in request.session:
            request.session['basket'] = {'items': {}}
        
        basket = request.session['basket']
        
       
        if str(item_id) in basket['items']:
            basket['items'][str(item_id)]['qty'] += 1
        else:
            basket['items'][str(item_id)] = {'qty': 1}
        
        
        request.session.modified = True
        
        return JsonResponse({
            'success': True,
            'message': f'{menu_item.name} added to basket',
            'basket_count': sum(item['qty'] for item in basket['items'].values())
        })
    except MenuItem.DoesNotExist:
        return JsonResponse({
            'success': False,
            'message': 'Menu item not found or unavailable'
        }, status=404)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': 'An error occurred'
        }, status=500)


@require_http_methods(["POST"])
def update_basket(request):
    """Update basket item quantity"""
    try:
        data = json.loads(request.body)
        item_id = str(data.get('item_id'))
        action = data.get('action')  
        
        if not item_id or not action:
            return JsonResponse({
                'success': False,
                'message': 'Missing required parameters'
            }, status=400)
        
        basket = request.session.get('basket', {'items': {}})
        
        if item_id in basket['items']:
            if action == 'increase':
                basket['items'][item_id]['qty'] += 1
            elif action == 'decrease':
                basket['items'][item_id]['qty'] -= 1
                
                # Remove item if quantity is 0 or less
                if basket['items'][item_id]['qty'] <= 0:
                    del basket['items'][item_id]
            else:
                return JsonResponse({
                    'success': False,
                    'message': 'Invalid action'
                }, status=400)
            
            request.session['basket'] = basket
            request.session.modified = True
            
            return JsonResponse({
                'success': True,
                'basket_count': sum(item['qty'] for item in basket['items'].values())
            })
        
        return JsonResponse({
            'success': False,
            'message': 'Item not in basket'
        }, status=400)
        
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'message': 'Invalid JSON data'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': 'An error occurred'
        }, status=500)


@require_http_methods(["POST"])
def remove_from_basket(request):
    """Remove item from basket completely"""
    try:
        data = json.loads(request.body)
        item_id = str(data.get('item_id'))
        
        if not item_id:
            return JsonResponse({
                'success': False,
                'message': 'Missing item ID'
            }, status=400)
        
        basket = request.session.get('basket', {'items': {}})
        
        if item_id in basket['items']:
            del basket['items'][item_id]
            
            request.session['basket'] = basket
            request.session.modified = True
            
            return JsonResponse({
                'success': True,
                'basket_count': sum(item['qty'] for item in basket['items'].values())
            })
        
        return JsonResponse({
            'success': False,
            'message': 'Item not in basket'
        }, status=400)
        
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'message': 'Invalid JSON data'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': 'An error occurred'
        }, status=500)