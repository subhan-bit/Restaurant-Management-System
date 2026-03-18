from menu.models import MenuItem, Ingredient
from decimal import Decimal

class Basket:
    SESSION_KEY = "basket"

    def __init__(self, request):
        self.session = request.session
        if self.SESSION_KEY not in self.session:
            self.session[self.SESSION_KEY] = {"items": {}}
        self.data = self.session[self.SESSION_KEY]

    def save(self):
        self.session[self.SESSION_KEY] = self.data
        self.session.modified = True

    def add(self, item_id, qty=1, ingredient_ids=None):
        item_id = str(item_id)
        
        # 1. Create a UNIQUE KEY for this specific version of the item
        # We sort the ingredient IDs so [1, 2] is the same as [2, 1]
        ing_list = sorted(ingredient_ids) if ingredient_ids else []
        ing_str = "_".join(map(str, ing_list))
        unique_key = f"{item_id}_{ing_str}" # Example: "5_1" for Burger with Cheese

        # 2. Check if THIS SPECIFIC VERSION is already in the basket
        if unique_key not in self.data["items"]:
            self.data["items"][unique_key] = {
                "item_id": item_id,
                "qty": 0,
                "ingredients": ing_list
            }
        
        self.data["items"][unique_key]["qty"] += qty
        self.save()

    def update(self, unique_key, action):
        # Buttons now use the unique_key string
        if unique_key in self.data["items"]:
            if action == "increase":
                self.data["items"][unique_key]["qty"] += 1
            elif action == "decrease":
                self.data["items"][unique_key]["qty"] -= 1

            if self.data["items"][unique_key]["qty"] <= 0:
                self.remove(unique_key)
            else:
                self.save()

    def remove(self, unique_key):
        if unique_key in self.data["items"]:
            del self.data["items"][unique_key]
            self.save()

    def get_items(self):
        basket_items = []
        for unique_key, item_data in self.data["items"].items():
            try:
                menu_item = MenuItem.objects.get(id=item_data["item_id"])
                ingredients = Ingredient.objects.filter(id__in=item_data.get("ingredients", []))
            except MenuItem.DoesNotExist:
                continue

            quantity = item_data["qty"]
            extra_price = sum(ing.extra_price for ing in ingredients)
            unit_price = menu_item.price + extra_price
            
            basket_items.append({
                "unique_key": unique_key, # Crucial for the buttons to work!
                "menu_item": menu_item,
                "ingredients": ingredients,
                "quantity": quantity,
                "subtotal": unit_price * quantity,
            })
        return basket_items

    def get_total(self):
        return sum(item["subtotal"] for item in self.get_items())