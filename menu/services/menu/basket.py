from menu.models import MenuItem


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

    def add(self, item_id, qty=1):
        item_id = str(item_id)

        if item_id not in self.data["items"]:
            self.data["items"][item_id] = {"qty": 0}

        self.data["items"][item_id]["qty"] += qty
        self.save()

    def update(self, item_id, action):
        item_id = str(item_id)

        if item_id not in self.data["items"]:
            return

        if action == "increase":
            self.data["items"][item_id]["qty"] += 1
        elif action == "decrease":
            self.data["items"][item_id]["qty"] -= 1

        if self.data["items"][item_id]["qty"] <= 0:
            self.remove(item_id)
        else:
            self.save()

    def remove(self, item_id):
        item_id = str(item_id)

        if item_id in self.data["items"]:
            del self.data["items"][item_id]
            self.save()

    def clear(self):
        self.data = {"items": {}}
        self.save()

    def get_items(self):
        basket_items = []

        for item_id, item_data in self.data["items"].items():
            try:
                menu_item = MenuItem.objects.get(id=item_id)
            except MenuItem.DoesNotExist:
                continue

            quantity = item_data["qty"]
            subtotal = menu_item.price * quantity

            basket_items.append({
                "menu_item": menu_item,
                "quantity": quantity,
                "subtotal": subtotal,
            })

        return basket_items

    def get_total(self):
        return sum(item["subtotal"] for item in self.get_items())