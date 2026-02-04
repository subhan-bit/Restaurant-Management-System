from django.db import models
from orders.models import Order

class Alert(models.Model):
    TYPE_CHOICES = [
        ('PLACED', 'Placed'),
        ('PREPARING', 'Preparing'),
        ('READY', 'Ready'),
        ('SERVED', 'Served'),
        ('CANCELLED', 'Cancelled'),
    ]
    order_item = models.ForeignKey(Order, on_delete=models.CASCADE)
    message = models.CharField(max_length=200)
    alert_type = models.CharField(max_length=30,choices=TYPE_CHOICES,default='PLACED')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"Alert {self.id} - Order {self.order.id}"

# Create your models here.
