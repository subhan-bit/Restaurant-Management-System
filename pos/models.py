from decimal import Decimal
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from orders.models import Order


class Payment(models.Model):
    METHOD_CHOICES = [
        ('CASH', 'Cash'),
        ('CARD', 'Card (in-person)'),
        ('STRIPE', 'Stripe (card / Apple Pay / Google Pay)'),
    ]

    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='payment')
    method = models.CharField(max_length=10, choices=METHOD_CHOICES)
    stripe_payment_intent_id = models.CharField(max_length=255, blank=True, null=True)
    amount_tendered = models.DecimalField(
        max_digits=8, decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))]
    )
    change_given = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal("0.00"))
    taken_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payment for Order {self.order_id} ({self.method})"