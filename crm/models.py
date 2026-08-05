from django.db import models
from django.core.validators import MinValueValidator


class Customer(models.Model):
    name = models.CharField(max_length=200)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)

    loyalty_points = models.PositiveIntegerField(default=0)
    notes = models.TextField(
        blank=True,
        help_text="Preferences, allergies, VIP notes, etc."
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    @property
    def total_spent(self):
        from orders.models import Order
        orders = Order.objects.filter(customer=self, paid=True)
        total = 0
        for order in orders:
            total += sum(item.price * item.quantity for item in order.items.all())
        return total

    @property
    def order_count(self):
        from orders.models import Order
        return Order.objects.filter(customer=self).count()

    def add_loyalty_points(self, amount):
        """1 point per £1 spent, called when an order is marked paid."""
        points = int(amount)
        self.loyalty_points += points
        self.save(update_fields=["loyalty_points"])