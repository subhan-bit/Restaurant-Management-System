from django.db import models
from orders.models import Order
from django.contrib.auth.models import User


class Alert(models.Model):
    waiter = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )
    order_item = models.ForeignKey(Order, on_delete=models.CASCADE)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    resolved = models.BooleanField(default=False)
    help_requested = models.BooleanField(default=False)
    def __str__(self):
        return self.message


class HelpRequest(models.Model):
    waiter = models.ForeignKey(User, on_delete=models.CASCADE)
    order_item = models.ForeignKey(Order, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Help request for Order {self.order_item.id}"


# Create your models here.
class WaiterCall(models.Model):
    table_number = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_resolved = models.BooleanField(default=False)

    def __str__(self):
        return f"Table {self.table_number} - {self.created_at}"