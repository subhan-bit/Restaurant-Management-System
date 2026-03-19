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
        """Unpaid orders appear in the alerts dashboard."""
        Order.objects.create(name='Alice', table='3', service_type='TABLE', paid=False)
        response = self.client.get(reverse('alerts:index'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['unpaid_orders'].count(), 1)

    def test_unpaid_tables_excludes_paid_orders(self):
        """Paid orders do not appear in the alerts dashboard."""
        Order.objects.create(name='Bob', table='4', service_type='TABLE', paid=True)
        response = self.client.get(reverse('alerts:index'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['unpaid_orders'].count(), 0)

    def test_unpaid_tables_excludes_cancelled_orders(self):
        """Cancelled orders do not appear in the alerts dashboard."""
        Order.objects.create(name='Carol', table='5', service_type='TABLE', paid=False, status='CANCELLED')
        response = self.client.get(reverse('alerts:index'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['unpaid_orders'].count(), 0)

    def test_mark_order_paid_marks_as_paid(self):
        """POSTing to mark_order_paid sets paid=True on the order."""
        order = Order.objects.create(name='Dave', table='6', service_type='TABLE', paid=False)
        response = self.client.post(reverse('alerts:mark_order_paid', args=[order.id]))
        self.assertRedirects(response, reverse('alerts:index'))
        order.refresh_from_db()
        self.assertTrue(order.paid)

    def test_mark_order_paid_get_redirects_without_change(self):
        """GET requests to mark_order_paid redirect without modifying the order."""
        order = Order.objects.create(name='Eve', table='7', service_type='TABLE', paid=False)
        response = self.client.get(reverse('alerts:mark_order_paid', args=[order.id]))
        self.assertRedirects(response, reverse('alerts:index'))
        order.refresh_from_db()
        self.assertFalse(order.paid)


class WaiterHelpRequestTest(TestCase):
    """Tests for the waiter help-request feature (issue #16)."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='waiter1', password='pass')
        self.waiter = Waiter.objects.create(user=self.user)
        from alerts.models import Table
        self.table = Table.objects.create(number=9, current_waiter=self.waiter)
        self.client.login(username='waiter1', password='pass')

    def test_help_request_creates_waiter_call(self):
        """Posting help_request for an owned table creates a WaiterCall."""
        from alerts.models import WaiterCall
        response = self.client.post(reverse('alerts:index'), {
            'action': 'help_request',
            'table_id': self.table.id,
        })
        self.assertRedirects(response, reverse('alerts:index'))
        self.assertEqual(WaiterCall.objects.count(), 1)
        wc = WaiterCall.objects.first()
        self.assertEqual(wc.table_number, self.table.number)
        self.assertFalse(wc.is_resolved)

    def test_help_request_appears_in_active_alerts(self):
        """A WaiterCall created via help_request shows up in the alerts list."""
        from alerts.models import WaiterCall
        self.client.post(reverse('alerts:index'), {
            'action': 'help_request',
            'table_id': self.table.id,
        })
        response = self.client.get(reverse('alerts:index'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['alerts']), 1)

    def test_help_request_for_unowned_table_is_ignored(self):
        """A waiter cannot request help for a table they do not own."""
        from alerts.models import Table, WaiterCall
        other_table = Table.objects.create(number=10)  # no waiter assigned
        self.client.post(reverse('alerts:index'), {
            'action': 'help_request',
            'table_id': other_table.id,
        })
        self.assertEqual(WaiterCall.objects.count(), 0)

    def test_unauthenticated_help_request_is_rejected(self):
        """Unauthenticated users cannot create a help request."""
        from alerts.models import WaiterCall
        self.client.logout()
        response = self.client.post(reverse('alerts:index'), {
            'action': 'help_request',
            'table_id': self.table.id,
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(WaiterCall.objects.count(), 0)

    def test_help_request_waiter_call_can_be_resolved(self):
        """Another waiter can mark the help WaiterCall as resolved."""
        from alerts.models import WaiterCall
        wc = WaiterCall.objects.create(table_number=self.table.number)
        self.client.post(reverse('alerts:index'), {
            'alert_type': 'waiter',
            'alert_id': wc.id,
        })
        wc.refresh_from_db()
        self.assertTrue(wc.is_resolved)

