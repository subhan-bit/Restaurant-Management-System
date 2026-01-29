from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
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
        self.assertEqual(order.status, "PLACED")
        self.assertIsNotNone(order.created_at)
    
    def test_order_default_status(self):
        """Test that new orders have default status of PLACED"""
        order = Order.objects.create(
            menu_item=self.menu_item,
            name="Jane Smith",
            table="3"
        )
        self.assertEqual(order.status, "PLACED")
    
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
        self.assertEqual(order.status, 'PLACED')
    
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

