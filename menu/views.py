from decimal import Decimal, InvalidOperation
from menu.services.menu.basket import Basket
from django.conf import settings
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from .models import MenuItem
import json

# NOTE: For this project use FBV's (Function Based Views) not CBV's (Class Based Views)

def _apply_menu_filters(request, qs):
    """
    Filters via query params:
      ?vegan=1
      ?vegetarian=1
      ?allergen=gluten
      ?max_calories=600
      ?max_price=9.99
      ?q=pizza
    """
    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(name__icontains=q)

    allergen = request.GET.get("allergen", "").strip()
    if allergen:
        qs = qs.filter(allergies__icontains=allergen)

    if request.GET.get("vegan") == "1":
        qs = qs.filter(is_vegan=True)

    if request.GET.get("vegetarian") == "1":
        # vegetarian includes vegan items too, unless you want “veg but not vegan”
        qs = qs.filter(is_vegetarian=True) | qs.filter(is_vegan=True)

    max_calories = request.GET.get("max_calories", "").strip()
    if max_calories.isdigit():
        qs = qs.filter(calories__lte=int(max_calories))

    max_price = request.GET.get("max_price", "").strip()
    if max_price:
        try:
            qs = qs.filter(price__lte=Decimal(max_price))
        except (InvalidOperation, ValueError):
            pass  # ignore invalid input

    return qs

def index(request):
    return render(request, "menu/index.html")


def menu_list(request):
    items = MenuItem.objects.filter(available=True)
    items = _apply_menu_filters(request, items).distinct()

    return render(request, "menu/menu_list.html", {
        "items": items,
        "filters": request.GET,  # so templates can keep values
    })


def menu_full(request):
    items = MenuItem.objects.filter(available=True)
    items = _apply_menu_filters(request, items).distinct()

    basket = Basket(request)

    context = {
        "items": items,
        "basket_items": basket.get_items(),
        "basket_total": basket.get_total(),
        "filters": request.GET,
        "media_url": settings.MEDIA_URL,
    }
    return render(request, "menu/menu_full.html", context)


@require_http_methods(["POST"])
def add_to_basket(request, item_id):
    try:
        # Read the ingredient_ids from the JSON body sent by basket.js
        data = json.loads(request.body)
        ingredient_ids = data.get("ingredient_ids", [])
        
        basket = Basket(request)
        # Pass the ingredient list to the basket service
        basket.add(item_id, qty=1, ingredient_ids=ingredient_ids)

        return JsonResponse({"success": True})
    except Exception as e:
        # Returns the specific error to the frontend for debugging
        return JsonResponse({"success": False, "message": str(e)}, status=400)


@require_http_methods(["POST"])
def update_basket(request):
    try:
        data = json.loads(request.body)
        basket = Basket(request)
        # Note: data["item_id"] now carries the unique_key string
        basket.update(data["item_id"], data["action"])
        return JsonResponse({"success": True})
    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)}, status=400)


@require_http_methods(["POST"])
def remove_from_basket(request):
    try:
        data = json.loads(request.body)
        basket = Basket(request)
        # Note: data["item_id"] now carries the unique_key string
        basket.remove(data["item_id"])
        return JsonResponse({"success": True})
    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)}, status=400)