from menu.models import MenuItem


class Basket:
    SESSION_KEY = "basket"

    def __init__(self, request):
        self.session = request.session
        self.data = self.session.get(self.SESSION_KEY, {"items": {}})

    def get_items(self):
        """
        Returns a list of basket line items compatible with existing views.
        """
        basket_items = []

        for item_id, item_data in self.data["items"].items():
            try:
                menu_item = MenuItem.objects.get(id=item_id)
            except MenuItem.DoesNotExist:
                continue

            quantity = item_data.get("qty", 0)
            subtotal = menu_item.price * quantity

            basket_items.append({
                "menu_item": menu_item,
                "quantity": quantity,
                "subtotal": subtotal,
            })

        return basket_items

    def get_total(self):
        """
        Returns total price of basket.
        """
        total = 0

        for item in self.get_items():
            total += item["subtotal"]

        return total
