from django.test import TestCase
from orders.models import Order, MenuItem
from alerts.models import Alert

class AlertModelTest(TestCase):
    """Test cases for the Alert model"""
    
    def setUp(self):
        self.menu_item = MenuItem.objects.create(
            name="Burger",
            price=5.99,
            calories=800
        )

    def test_no_alert_created_when_order_not_ready(self):
        order = Order.objects.create(
            menu_item=self.menu_item,
            name="John",
            table="5",
            status="PLACED"
        )

        self.assertEqual(Alert.objects.count(), 0)

    def test_alert_created_when_order_ready(self):
        order = Order.objects.create(
            menu_item=self.menu_item,
            name="John",
            table="5",
            status="PLACED"
        )

        order.status = "READY"
        order.save()

        self.assertEqual(Alert.objects.count(), 1)
        alert = Alert.objects.first()
        self.assertEqual(alert.order_item, order)
        self.assertIn("ready", alert.message.lower())

    def test_alert_deleted_when_order_not_ready(self):
        order = Order.objects.create(
            menu_item=self.menu_item,
            name="John",
            table="5",
            status="READY"
        )

        self.assertEqual(Alert.objects.count(), 1)

        order.status = "SERVED"
        order.save()

        self.assertEqual(Alert.objects.count(), 0)

    def test_no_duplicate_alerts_for_same_order(self):
        order = Order.objects.create(
            menu_item=self.menu_item,
            name="John",
            table="5",
            status="READY"
        )

        order.save()
        order.save()

        self.assertEqual(Alert.objects.count(), 1)
