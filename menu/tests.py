from django.test import TestCase
from django.urls import reverse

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
