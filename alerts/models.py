from django.db import models
from orders.models import Order

class Alert(models.Model):
    order_item = models.ForeignKey(Order, on_delete=models.CASCADE,related_name="alerts")
    message = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"Alert {self.id} - Order {self.order_item.id}"


# Create your models here.
class WaiterCall(models.Model):
    table_number = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_resolved = models.BooleanField(default=False)

    def __str__(self):
        return f"Table {self.table_number} - {self.created_at}"