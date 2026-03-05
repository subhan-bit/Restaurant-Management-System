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

    def test_menu_full_view_status_code(self):
        url = reverse("menu:menu_full")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_menu_full_shows_only_available_items(self):
        url = reverse("menu:menu_full")
        response = self.client.get(url)

        items = response.context["items"]

        self.assertIn(self.available_item, items)
        for item in items:
            self.assertTrue(item.available)

    def test_menu_list_renders_dietary_data(self):
        # Create one item with the new data
        MenuItem.objects.create(
            name="Vegan Pizza",
            price=5.00,
            calories=400,
            is_vegan=True,
            allergies="Gluten",
            available=True
        )
        
        url = reverse("menu:menu_full")
        response = self.client.get(url)
        
        # Verify only the new data fields are present in the HTML
        self.assertContains(response, "Gluten")
        self.assertContains(response, "Vegan")
        self.assertContains(response, "400 kcal")        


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
        
class MenuItemModelTests(TestCase):
    def test_defaults(self):
        item = MenuItem.objects.create(
            name="Test Item",
            description="desc",
            price=2.50,
            calories=100,
            # don’t set available/is_vegan/is_vegetarian (testing defaults)
        )
        self.assertTrue(item.available)
        self.assertFalse(item.is_vegan)
        self.assertFalse(item.is_vegetarian)

    def test_str_returns_name(self):
        item = MenuItem.objects.create(
            name="Pizza",
            description="desc",
            price=5.00,
            calories=400,
        )
        self.assertEqual(str(item), "Pizza")

    def test_allergies_can_be_blank(self):
        item = MenuItem.objects.create(
            name="Burger",
            description="desc",
            price=6.00,
            calories=600,
            allergies="",  # should be allowed
        )
        self.assertEqual(item.allergies, "")
class MenuFilterTests(TestCase):
    def setUp(self):
        # 1. Create a Vegan item
        self.vegan_salad = MenuItem.objects.create(
            name="Vegan Salad",
            price=5.00,
            calories=200,
            is_vegan=True,
            is_vegetarian=True,
            available=True
        )
        # 2. Create a Meat item (Not Vegan/Not Vegetarian)
        self.meat_burger = MenuItem.objects.create(
            name="Beef Burger",
            price=10.00,
            calories=800,
            is_vegan=False,
            is_vegetarian=False,
            allergies="Gluten",
            available=True
        )

    def test_filter_vegan_checkbox(self):
        # Simulate checking the 'Vegan' checkbox in the teammate's form
        url = reverse("menu:menu_full") + "?vegan=1"
        response = self.client.get(url)
        self.assertContains(response, "Vegan Salad")
        self.assertNotContains(response, "Beef Burger")

    def test_filter_by_max_calories(self):
        # Simulate entering '300' in the max calories input
        url = reverse("menu:menu_full") + "?max_calories=300"
        response = self.client.get(url)
        self.assertContains(response, "Vegan Salad")
        self.assertNotContains(response, "Beef Burger")

    def test_search_by_name(self):
        # Simulate entering 'Salad' in the search bar
        url = reverse("menu:menu_full") + "?q=Salad"
        response = self.client.get(url)
        self.assertContains(response, "Vegan Salad")
        self.assertNotContains(response, "Beef Burger")