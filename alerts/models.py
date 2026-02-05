from django.db import models
from orders.models import Order

class Alert(models.Model):
    order_item = models.ForeignKey(Order, on_delete=models.CASCADE,related_name="alerts")
    message = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"Alert {self.id} - Order {self.order_item.id}"


# Create your models here.
