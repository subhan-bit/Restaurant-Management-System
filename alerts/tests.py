from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from orders.models import Order, MenuItem
from alerts.models import Alert, Waiter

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
            name="John",
            table="5",
            status="PLACED"
        )

        self.assertEqual(Alert.objects.count(), 0)

    def test_alert_created_when_order_ready(self):
        order = Order.objects.create(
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
            name="John",
            table="5",
            status="READY"
        )

        order.save()
        order.save()

        self.assertEqual(Alert.objects.count(), 1)

class UnpaidTablesViewTest(TestCase):
    """Tests for the unpaid_tables and mark_order_paid views."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='waiter1', password='pass')
        Waiter.objects.create(user=self.user)
        self.client.login(username='waiter1', password='pass')

    def test_unpaid_tables_shows_unpaid_orders(self):
        """Unpaid orders appear in the unpaid tables view."""
        Order.objects.create(name='Alice', table='3', service_type='TABLE', paid=False)
        response = self.client.get(reverse('alerts:unpaid_tables'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['unpaid_orders'].count(), 1)

    def test_unpaid_tables_excludes_paid_orders(self):
        """Paid orders do not appear in the unpaid tables view."""
        Order.objects.create(name='Bob', table='4', service_type='TABLE', paid=True)
        response = self.client.get(reverse('alerts:unpaid_tables'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['unpaid_orders'].count(), 0)

    def test_unpaid_tables_excludes_cancelled_orders(self):
        """Cancelled orders do not appear in the unpaid tables view."""
        Order.objects.create(name='Carol', table='5', service_type='TABLE', paid=False, status='CANCELLED')
        response = self.client.get(reverse('alerts:unpaid_tables'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['unpaid_orders'].count(), 0)

    def test_mark_order_paid_marks_as_paid(self):
        """POSTing to mark_order_paid sets paid=True on the order."""
        order = Order.objects.create(name='Dave', table='6', service_type='TABLE', paid=False)
        response = self.client.post(reverse('alerts:mark_order_paid', args=[order.id]))
        self.assertRedirects(response, reverse('alerts:unpaid_tables'))
        order.refresh_from_db()
        self.assertTrue(order.paid)

    def test_mark_order_paid_get_redirects_without_change(self):
        """GET requests to mark_order_paid redirect without modifying the order."""
        order = Order.objects.create(name='Eve', table='7', service_type='TABLE', paid=False)
        response = self.client.get(reverse('alerts:mark_order_paid', args=[order.id]))
        self.assertRedirects(response, reverse('alerts:unpaid_tables'))
        order.refresh_from_db()
        self.assertFalse(order.paid)

    def test_unpaid_tables_requires_login(self):
        """Unauthenticated users are redirected to login."""
        self.client.logout()
        response = self.client.get(reverse('alerts:unpaid_tables'))
        self.assertNotEqual(response.status_code, 200)