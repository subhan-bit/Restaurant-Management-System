from menu.services.menu.basket import Basket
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
    items = MenuItem.objects.filter(available=True)

    basket = Basket(request)

    context = {
        "items": items,
        "basket_items": basket.get_items(),
        "basket_total": basket.get_total(),
    }

    return render(request, "menu/menu_full.html", context)


@require_http_methods(["POST"])
def add_to_basket(request, item_id):
    basket = Basket(request)
    basket.add(item_id)

    return JsonResponse({"success": True})


@require_http_methods(["POST"])
def update_basket(request):
    data = json.loads(request.body)

    basket = Basket(request)
    basket.update(data["item_id"], data["action"])

    return JsonResponse({"success": True})


@require_http_methods(["POST"])
def remove_from_basket(request):
    data = json.loads(request.body)

    basket = Basket(request)
    basket.remove(data["item_id"])

    return JsonResponse({"success": True})