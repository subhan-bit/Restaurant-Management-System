from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta
from menu.models import MenuItem
from .models import Order


class OrderModelTest(TestCase):
    """Test cases for the Order model"""
    
    def setUp(self):
        """Set up test data"""
        self.menu_item = MenuItem.objects.create(
            name="Burger",
            description="Tasty burger",
            price=9.99,
            calories=500,
            available=True
        )
    
    def test_order_creation(self):
        """Test creating an order with all fields"""
        order = Order.objects.create(
            menu_item=self.menu_item,
            name="John Doe",
            table="5"
        )
        self.assertEqual(order.menu_item, self.menu_item)
        self.assertEqual(order.name, "John Doe")
        self.assertEqual(order.table, "5")
        self.assertEqual(order.status, "REQUESTED")
        self.assertIsNotNone(order.created_at)
    
    def test_order_default_status(self):
        """Test that new orders have default status of PLACED"""
        order = Order.objects.create(
            menu_item=self.menu_item,
            name="Jane Smith",
            table="3"
        )
        self.assertEqual(order.status, "REQUESTED")
    
    def test_order_str_representation(self):
        """Test the string representation of an order"""
        order = Order.objects.create(
            menu_item=self.menu_item,
            name="Test User",
            table="10"
        )
        expected = f"Order {order.id} - Test User (Table 10)"
        self.assertEqual(str(order), expected)
    
    def test_order_cascade_delete(self):
        """Test that orders are deleted when menu_item is deleted"""
        order = Order.objects.create(
            menu_item=self.menu_item,
            name="Test User",
            table="1"
        )
        order_id = order.id
        menu_item_id = self.menu_item.id
        MenuItem.objects.filter(id=menu_item_id).delete()
        self.assertFalse(Order.objects.filter(id=order_id).exists())
    
    def test_order_status_choices(self):
        """Test that order status can be changed to valid choices"""
        order = Order.objects.create(
            menu_item=self.menu_item,
            name="Test User",
            table="2"
        )
        for status_code, _ in Order.STATUS_CHOICES:
            order.status = status_code
            order.save()
            order.refresh_from_db()
            self.assertEqual(order.status, status_code)

    def test_order_requested_status(self):
        """Test that order status can be set to REQUESTED and behaves as expected"""
        order = Order.objects.create(
            menu_item=self.menu_item,
            name="Requested User",
            table="20"
        )
        order.status = 'REQUESTED'
        order.save()
        order.refresh_from_db()
        self.assertEqual(order.status, 'REQUESTED')


class OrderViewsTest(TestCase):
    """Test cases for Order views"""
    
    def setUp(self):
        """Set up test data"""
        self.menu_item = MenuItem.objects.create(
            name="Pizza",
            description="Cheese pizza",
            price=12.99,
            calories=800,
            available=True
        )
    
    def test_create_view_get(self):
        """Test the create view displays form on GET request"""
        response = self.client.get(reverse('orders:create'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'orders/order_form.html')
        self.assertIn('form', response.context)
    
    def test_create_view_get_with_menu_item_id(self):
        """Test the create view prefills menu_item when ID is provided"""
        response = self.client.get(
            reverse('orders:create'),
            {'menu_item_id': self.menu_item.id}
        )
        self.assertEqual(response.status_code, 200)
        form = response.context['form']
        self.assertEqual(form.initial.get('menu_item'), str(self.menu_item.id))
    
    def test_create_view_post_valid_data(self):
        """Test creating an order with valid POST data"""
        data = {
            'menu_item': self.menu_item.id,
            'name': 'Alice Johnson',
            'table': '7'
        }
        response = self.client.post(reverse('orders:create'), data)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Order.objects.count(), 1)
        order = Order.objects.first()
        self.assertEqual(order.name, 'Alice Johnson')
        self.assertEqual(order.table, '7')
        self.assertEqual(order.menu_item, self.menu_item)
        self.assertEqual(order.status, 'REQUESTED')
    
    def test_create_view_post_invalid_data(self):
        """Test creating an order with invalid POST data"""
        data = {
            'menu_item': '',
            'name': 'Bob Smith',
            'table': '3'
        }
        response = self.client.post(reverse('orders:create'), data)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Order.objects.count(), 0)
        form = response.context['form']
        self.assertIn('menu_item', form.errors)
    
    def test_create_view_redirects_after_success(self):
        """Test that create view redirects to home after successful order"""
        data = {
            'menu_item': self.menu_item.id,
            'name': 'Charlie Brown',
            'table': '4'
        }
        response = self.client.post(reverse('orders:create'), data)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('index'))

class OrderTimeTrackingTest(TestCase):
    """Tests for the order time tracking feature (User Story #11)."""

    def setUp(self):
        self.menu_item = MenuItem.objects.create(
            name="Pizza", description="Cheese pizza",
            price=12.99, calories=800, available=True
        )

    def test_timestamp_fields_default_to_null(self):
        """New orders should have no timestamps set."""
        order = Order.objects.create(menu_item=self.menu_item, name="Alice", table="1")
        self.assertIsNone(order.preparing_at)
        self.assertIsNone(order.ready_at)
        self.assertIsNone(order.served_at)

    def test_preparing_at_set_on_status_change(self):
        """preparing_at should be recorded when status changes to PREPARING."""
        order = Order.objects.create(menu_item=self.menu_item, name="Bob", table="2")
        order.status = 'PREPARING'
        order.save()
        order.refresh_from_db()
        self.assertIsNotNone(order.preparing_at)

    def test_ready_at_set_on_status_change(self):
        """ready_at should be recorded when status changes to READY."""
        order = Order.objects.create(menu_item=self.menu_item, name="Carol", table="3")
        order.status = 'READY'
        order.save()
        order.refresh_from_db()
        self.assertIsNotNone(order.ready_at)

    def test_served_at_set_on_status_change(self):
        """served_at should be recorded when status changes to SERVED."""
        order = Order.objects.create(menu_item=self.menu_item, name="Dave", table="4")
        order.status = 'SERVED'
        order.save()
        order.refresh_from_db()
        self.assertIsNotNone(order.served_at)

    def test_timestamp_not_overwritten_on_resave(self):
        """Timestamps should not change on subsequent saves."""
        order = Order.objects.create(menu_item=self.menu_item, name="Eve", table="5")
        order.status = 'PREPARING'
        order.save()
        first_timestamp = order.preparing_at
        order.save()
        order.refresh_from_db()
        self.assertEqual(order.preparing_at, first_timestamp)

    def test_time_since_placed_returns_value(self):
        """time_since_placed should return a non-N/A string."""
        order = Order.objects.create(menu_item=self.menu_item, name="Frank", table="6")
        self.assertNotEqual(order.time_since_placed(), 'N/A')

    def test_time_in_preparing_before_preparing(self):
        """time_in_preparing should return N/A before order starts preparing."""
        order = Order.objects.create(menu_item=self.menu_item, name="Grace", table="7")
        self.assertEqual(order.time_in_preparing(), 'N/A')

    def test_time_in_preparing_after_preparing(self):
        """time_in_preparing should return a duration once order is PREPARING."""
        order = Order.objects.create(menu_item=self.menu_item, name="Hank", table="8")
        order.status = 'PREPARING'
        order.save()
        self.assertNotEqual(order.time_in_preparing(), 'N/A')

    def test_time_waiting_for_delivery_before_ready(self):
        """time_waiting_for_delivery should return N/A before order is READY."""
        order = Order.objects.create(menu_item=self.menu_item, name="Iris", table="9")
        self.assertEqual(order.time_waiting_for_delivery(), 'N/A')

    def test_time_waiting_for_delivery_after_ready(self):
        """time_waiting_for_delivery should return a duration once order is READY."""
        order = Order.objects.create(menu_item=self.menu_item, name="Jack", table="10")
        order.status = 'READY'
        order.save()
        self.assertNotEqual(order.time_waiting_for_delivery(), 'N/A')

    def test_total_time_in_progress(self):
        """total_time should return 'In Progress' for unserved orders."""
        order = Order.objects.create(menu_item=self.menu_item, name="Kate", table="11")
        self.assertEqual(order.total_time(), 'In Progress')

    def test_total_time_after_served(self):
        """total_time should return a duration once the order is SERVED."""
        order = Order.objects.create(menu_item=self.menu_item, name="Leo", table="12")
        order.status = 'SERVED'
        order.save()
        self.assertNotEqual(order.total_time(), 'In Progress')

    def test_is_delayed_false_for_recent_order(self):
        """Recent orders should not be flagged as delayed."""
        order = Order.objects.create(menu_item=self.menu_item, name="Mia", table="13")
        self.assertFalse(order.is_delayed())

    def test_is_delayed_true_for_old_order(self):
        """Orders over 30 minutes old should be flagged as delayed."""
        order = Order.objects.create(menu_item=self.menu_item, name="Nick", table="14")
        Order.objects.filter(pk=order.pk).update(created_at=timezone.now() - timedelta(minutes=31))
        order.refresh_from_db()
        self.assertTrue(order.is_delayed())

    def test_is_delayed_false_for_served_order(self):
        """Served orders should never be flagged as delayed."""
        order = Order.objects.create(menu_item=self.menu_item, name="Olivia", table="15")
        Order.objects.filter(pk=order.pk).update(created_at=timezone.now() - timedelta(minutes=31))
        order.status = 'SERVED'
        order.save()
        self.assertFalse(order.is_delayed())