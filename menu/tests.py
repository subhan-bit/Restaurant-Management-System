from django.test import TestCase, RequestFactory
from django.urls import reverse

from .models import MenuItem
from .services.menu.basket import Basket

from .models import MenuItem

# Create your tests here.

class MenuListViewTests(TestCase):
    def setUp(self):
        # Available item (should appear)
        self.available_item = MenuItem.objects.create(
            name="Pizza",
            description="Test pizza",
            price=2.50,
            calories=500,
            available=True,
        )

        # Unavailable item (shouldnt appear)
        MenuItem.objects.create(
            name="Burger",
            description="Test burger",
            price=3.00,
            calories=600,
            available=False,
        )

    def test_menu_list_view_status_code(self):
        url = reverse("menu:menu_list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_menu_list_shows_only_available_items(self):
        url = reverse("menu:menu_list")
        response = self.client.get(url)

        items = response.context["items"]

        self.assertIn(self.available_item, items)
        for item in items:
            self.assertTrue(item.available)


class BasketServiceTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

        self.item = MenuItem.objects.create(
            name="Test Pizza",
            price=5.00,
            calories=400,
            available=True,
        )

    def _get_request_with_session(self):
        request = self.factory.get("/")
        request.session = {}
        return request


    # Test 1 — empty basket
    def test_empty_basket(self):
        request = self._get_request_with_session()

        basket = Basket(request)

        self.assertEqual(basket.get_items(), [])
        self.assertEqual(basket.get_total(), 0)


    # Test 2 — add item
    def test_add_item_to_basket(self):
        request = self._get_request_with_session()

        request.session["basket"] = {
            "items": {str(self.item.id): {"qty": 2}}
        }

        basket = Basket(request)

        items = basket.get_items()

        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["quantity"], 2)


    # Test 3 — total calculation
    def test_basket_total(self):
        request = self._get_request_with_session()

        request.session["basket"] = {
            "items": {str(self.item.id): {"qty": 3}}
        }

        basket = Basket(request)

        self.assertEqual(basket.get_total(), 15.00)  