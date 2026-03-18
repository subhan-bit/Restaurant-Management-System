from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta
from menu.models import MenuItem
from .models import Order, OrderItem


class OrderModelTest(TestCase):
    """Test cases for the Order model"""
    
    def test_order_creation(self):
        """Test creating an order with all required fields"""
        order = Order.objects.create(
            name="John Doe",
            table="5",
            service_type="TABLE"
        )
        self.assertEqual(order.name, "John Doe")
        self.assertEqual(order.table, "5")
        self.assertEqual(order.status, "REQUESTED")
        self.assertIsNotNone(order.created_at)
    
    def test_order_default_status(self):
        """Test that new orders have default status of REQUESTED"""
        order = Order.objects.create(
            name="Jane Smith",
            table="3",
            service_type="TABLE"
        )
        self.assertEqual(order.status, "REQUESTED")
    
    def test_order_str_representation(self):
        """Test the string representation of an order"""
        order = Order.objects.create(
            name="Test User",
            table="10",
            service_type="TABLE"
        )
        expected = f"Order {order.id} - Test User (Table 10)"
        self.assertEqual(str(order), expected)
    
    def test_order_status_choices(self):
        """Test that order status can be changed to valid choices"""
        order = Order.objects.create(
            name="Test User",
            table="2",
            service_type="TABLE"
        )
        for status_code, _ in Order.STATUS_CHOICES:
            order.status = status_code
            order.save()
            order.refresh_from_db()
            self.assertEqual(order.status, status_code)


class OrderItemModelTest(TestCase):
    """Test cases for the OrderItem model"""
    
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
            name="Test Order",
            table="5"
        )
    
    def test_order_item_creation(self):
        """Test creating an OrderItem"""
        item = OrderItem.objects.create(
            order=self.order,
            menu_item=self.menu_item,
            quantity=2,
            price=9.99
        )
        self.assertEqual(item.order, self.order)
        self.assertEqual(item.menu_item, self.menu_item)
        self.assertEqual(item.quantity, 2)
        self.assertEqual(item.price, 9.99)
    
    def test_order_item_str_representation(self):
        """Test the string representation of an OrderItem"""
        item = OrderItem.objects.create(
            order=self.order,
            menu_item=self.menu_item,
            quantity=3,
            price=9.99
        )
        expected = f"{self.menu_item.name} x3 in Order {self.order.id}"
        self.assertEqual(str(item), expected)
    
    def test_order_cascade_delete(self):
        """Test that OrderItems are deleted when Order is deleted"""
        item = OrderItem.objects.create(
            order=self.order,
            menu_item=self.menu_item,
            quantity=1,
            price=9.99
        )
        item_id = item.id
        self.order.delete()
        self.assertFalse(OrderItem.objects.filter(id=item_id).exists())
    
    def test_multiple_items_per_order(self):
        """Test that an order can have multiple items"""
        item1 = OrderItem.objects.create(
            order=self.order,
            menu_item=self.menu_item,
            quantity=2,
            price=9.99
        )
        
        menu_item2 = MenuItem.objects.create(
            name="Fries",
            price=4.99,
            calories=300,
            available=True
        )
        item2 = OrderItem.objects.create(
            order=self.order,
            menu_item=menu_item2,
            quantity=1,
            price=4.99
        )
        
        self.assertEqual(self.order.items.count(), 2)
        self.assertIn(item1, self.order.items.all())
        self.assertIn(item2, self.order.items.all())


class CheckoutViewTest(TestCase):
    """Test cases for the checkout view"""
    
    def setUp(self):
        """Set up test data"""
        self.menu_item = MenuItem.objects.create(
            name="Pizza",
            description="Cheese pizza",
            price=12.99,
            calories=800,
            available=True
        )
        self.client = Client()
    
    def test_checkout_view_get_empty_basket(self):
        """Test checkout view with empty basket"""
        response = self.client.get(reverse('orders:checkout'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'orders/checkout.html')
        self.assertEqual(len(response.context['basket_items']), 0)
    
    def test_checkout_view_get_with_basket(self):
        """Test checkout view displays basket items"""
        session = self.client.session
        session['basket'] = {
            'items': {
                str(self.menu_item.id): {'qty': 2}
            }
        }
        session.save()
        
        response = self.client.get(reverse('orders:checkout'))
        self.assertEqual(response.status_code, 200)
        self.assertGreater(len(response.context['basket_items']), 0)
    
    def test_checkout_view_post_creates_order(self):
        """Test that POST request creates Order and OrderItems"""
        session = self.client.session
        session['basket'] = {
            'items': {
                str(self.menu_item.id): {'qty': 2}
            }
        }
        session.save()
        
        data = {
            'name': 'John Doe',
            'table': '5',
            'service_type': 'TABLE',
            'cardholder_name': 'John Doe',
            'card_number': '4242 4242 4242 4242',
            'expiry_date': '12/30',
            'cvv': '123',
        }
        response = self.client.post(reverse('orders:checkout'), data)
        
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Order.objects.count(), 1)
        order = Order.objects.first()
        self.assertEqual(order.name, 'John Doe')
        self.assertEqual(order.table, '5')
        self.assertEqual(order.items.count(), 1)
        item = order.items.first()
        self.assertEqual(item.quantity, 2)
    
    def test_checkout_view_post_clears_basket(self):
        """Test that basket is cleared after order creation"""
        session = self.client.session
        session['basket'] = {
            'items': {
                str(self.menu_item.id): {'qty': 1}
            }
        }
        session.save()
        
        data = {
            'name': 'Jane Doe',
            'table': '3',
            'cardholder_name': 'Jane Doe',
            'card_number': '4111 1111 1111 1111',
            'expiry_date': '11/30',
            'cvv': '321',
        }
        response = self.client.post(reverse('orders:checkout'), data)
        
        # Get the new session
        response = self.client.get(reverse('orders:checkout'))
        self.assertEqual(len(response.context['basket_items']), 0)


class OrderTimeTrackingTest(TestCase):
    """Tests for the order time tracking feature (User Story #11)."""

    def setUp(self):
        pass

    def test_timestamp_fields_default_to_null(self):
        """New orders should have no timestamps set."""
        order = Order.objects.create(name="Alice", table="1")
        self.assertIsNone(order.preparing_at)
        self.assertIsNone(order.ready_at)
        self.assertIsNone(order.served_at)

    def test_preparing_at_set_on_status_change(self):
        """preparing_at should be recorded when status changes to PREPARING."""
        order = Order.objects.create(name="Bob", table="2")
        order.status = 'PREPARING'
        order.save()
        order.refresh_from_db()
        self.assertIsNotNone(order.preparing_at)

    def test_ready_at_set_on_status_change(self):
        """ready_at should be recorded when status changes to READY."""
        order = Order.objects.create(name="Carol", table="3")
        order.status = 'READY'
        order.save()
        order.refresh_from_db()
        self.assertIsNotNone(order.ready_at)

    def test_served_at_set_on_status_change(self):
        """served_at should be recorded when status changes to SERVED."""
        order = Order.objects.create(name="Dave", table="4")
        order.status = 'SERVED'
        order.save()
        order.refresh_from_db()
        self.assertIsNotNone(order.served_at)

    def test_timestamp_not_overwritten_on_resave(self):
        """Timestamps should not change on subsequent saves."""
        order = Order.objects.create(name="Eve", table="5")
        order.status = 'PREPARING'
        order.save()
        first_timestamp = order.preparing_at
        order.save()
        order.refresh_from_db()
        self.assertEqual(order.preparing_at, first_timestamp)

    def test_time_since_placed_returns_value(self):
        """time_since_placed should return a non-N/A string."""
        order = Order.objects.create(name="Frank", table="6")
        self.assertNotEqual(order.time_since_placed(), 'N/A')

    def test_time_in_preparing_before_preparing(self):
        """time_in_preparing should return N/A before order starts preparing."""
        order = Order.objects.create(name="Grace", table="7")
        self.assertEqual(order.time_in_preparing(), 'N/A')

    def test_time_in_preparing_after_preparing(self):
        """time_in_preparing should return a duration once order is PREPARING."""
        order = Order.objects.create(name="Hank", table="8")
        order.status = 'PREPARING'
        order.save()
        self.assertNotEqual(order.time_in_preparing(), 'N/A')

    def test_time_waiting_for_delivery_before_ready(self):
        """time_waiting_for_delivery should return N/A before order is READY."""
        order = Order.objects.create(name="Iris", table="9")
        self.assertEqual(order.time_waiting_for_delivery(), 'N/A')

    def test_time_waiting_for_delivery_after_ready(self):
        """time_waiting_for_delivery should return a duration once order is READY."""
        order = Order.objects.create(name="Jack", table="10")
        order.status = 'READY'
        order.save()
        self.assertNotEqual(order.time_waiting_for_delivery(), 'N/A')

    def test_total_time_in_progress(self):
        """total_time should return 'In Progress' for unserved orders."""
        order = Order.objects.create(name="Kate", table="11")
        self.assertEqual(order.total_time(), 'In Progress')

    def test_total_time_after_served(self):
        """total_time should return a duration once the order is SERVED."""
        order = Order.objects.create(name="Leo", table="12")
        order.status = 'SERVED'
        order.save()
        self.assertNotEqual(order.total_time(), 'In Progress')

    def test_is_delayed_false_for_recent_order(self):
        """Recent orders should not be flagged as delayed."""
        order = Order.objects.create(name="Mia", table="13")
        self.assertFalse(order.is_delayed())

    def test_is_delayed_true_for_old_order(self):
        """Orders over 30 minutes old should be flagged as delayed."""
        order = Order.objects.create(name="Nick", table="14")
        Order.objects.filter(pk=order.pk).update(created_at=timezone.now() - timedelta(minutes=31))
        order.refresh_from_db()
        self.assertTrue(order.is_delayed())

    def test_is_delayed_false_for_served_order(self):
        """Served orders should never be flagged as delayed."""
        order = Order.objects.create(name="Olivia", table="15")
        Order.objects.filter(pk=order.pk).update(created_at=timezone.now() - timedelta(minutes=31))
        order.status = 'SERVED'
        order.save()
        self.assertFalse(order.is_delayed())


class PayAtTableCheckoutTest(TestCase):
    """Tests for pay-at-table checkout feature."""

    def setUp(self):
        self.menu_item = MenuItem.objects.create(
            name="Steak",
            description="Grilled steak",
            price=18.99,
            calories=700,
            available=True,
        )
        self.client = Client()
        session = self.client.session
        session['basket'] = {'items': {str(self.menu_item.id): {'qty': 1}}}
        session.save()

    def test_pay_online_sets_paid_true(self):
        """Paying online marks the order as paid."""
        data = {
            'name': 'Alice',
            'table': '3',
            'service_type': 'TABLE',
            'payment_method': 'online',
            'cardholder_name': 'Alice',
            'card_number': '4242424242424242',
            'expiry_date': '12/30',
            'cvv': '123',
        }
        response = self.client.post(reverse('orders:checkout'), data)
        self.assertEqual(response.status_code, 302)
        order = Order.objects.first()
        self.assertTrue(order.paid)

    def test_pay_at_table_sets_paid_false(self):
        """Choosing pay-at-table leaves the order unpaid."""
        data = {
            'name': 'Bob',
            'table': '7',
            'service_type': 'TABLE',
            'payment_method': 'table',
        }
        response = self.client.post(reverse('orders:checkout'), data)
        self.assertEqual(response.status_code, 302)
        order = Order.objects.first()
        self.assertFalse(order.paid)

    def test_pay_at_table_no_card_required(self):
        """Pay-at-table succeeds without card details."""
        data = {
            'name': 'Carol',
            'table': '2',
            'service_type': 'TABLE',
            'payment_method': 'table',
        }
        response = self.client.post(reverse('orders:checkout'), data)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Order.objects.count(), 1)

    def test_pay_at_table_requires_table_service(self):
        """Pay-at-table is rejected for pickup orders."""
        data = {
            'name': 'Dave',
            'service_type': 'PICKUP',
            'payment_method': 'table',
        }
        response = self.client.post(reverse('orders:checkout'), data)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'only available for table service')
        self.assertEqual(Order.objects.count(), 0)

    def test_pay_online_with_bad_card_rejected(self):
        """Online payment with invalid card is rejected."""
        data = {
            'name': 'Eve',
            'table': '4',
            'service_type': 'TABLE',
            'payment_method': 'online',
            'cardholder_name': 'Eve',
            'card_number': '0000000000000000',
            'expiry_date': '12/30',
            'cvv': '123',
        }
        response = self.client.post(reverse('orders:checkout'), data)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Order.objects.count(), 0)

    def test_new_order_defaults_paid_false(self):
        """Orders default to unpaid."""
        order = Order.objects.create(name='Test', table='1', service_type='TABLE')
        self.assertFalse(order.paid)