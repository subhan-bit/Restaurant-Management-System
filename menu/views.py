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

    # Display a list of available menu items to the customer.
    
    items = MenuItem.objects.filter(available=True)

    basket = request.session.get('basket', {'items': {}})
    return render(request, "menu/menu_full.html", {"items": items, "basket": basket})
