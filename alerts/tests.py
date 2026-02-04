from django.test import TestCase
from orders.models import Order, MenuItem
from alerts.models import Alert

class AlertModelTest(TestCase):
    """Test cases for the Alert model"""

    def setUp(self):
        """Set up test data"""
        self.menu_item = MenuItem.objects.create(
            name="Burger",
            description="Tasty burger",
            price=9.99,
            calories=500,
            available=True
        )
        self.order = Order.objects.create(
            menu_item=self.menu_item,
            name="Peter Pan",
            table="5"
        )
    
    def test_alert_creation(self):
        """Test creating an alert with all fields"""
        alert = Alert.objects.create(
            order=self.order,
            alert_type="PLACED",
            message="Order has been placed"
        )
        self.assertEqual(alert.order, self.order)
        self.assertEqual(alert.alert_type, "PLACED")
        self.assertEqual(alert.message, "Order has been placed")
        self.assertIsNotNone(alert.created_at)

    def test_alert_default_type(self):
        """Test that new alerts have default type if specified in model"""
        alert = Alert.objects.create(
            order=self.order,
            message="Default type alert"
        )
        self.assertEqual(alert.alert_type, "PLACED")  # default in model

    def test_alert_str_representation(self):
        """Test the string representation of an alert"""
        alert = Alert.objects.create(
            order=self.order,
            alert_type="READY",
            message="Order is ready"
        )
        expected = f"Alert {alert.id} - Order {self.order.id}"
        self.assertEqual(str(alert), expected)

    def test_alert_cascade_delete(self):
        """Test that alerts are deleted when the related order is deleted"""
        alert = Alert.objects.create(
            order=self.order,
            alert_type="PLACED",
            message="Order placed"
        )
        alert_id = alert.id
        order_id = self.order.id
        self.order.delete()
        self.assertFalse(Alert.objects.filter(id=alert_id).exists())

    def test_alert_type_choices(self):
        """Test that alert_type can be set to valid choices"""
        for code, _ in Alert.TYPE_CHOICES:
            alert = Alert.objects.create(
                order=self.order,
                alert_type=code,
                message=f"Alert type {code}"
            )
            alert.refresh_from_db()
            self.assertEqual(alert.alert_type, code)
