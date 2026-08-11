from datetime import timedelta
from django.db import models
from django.utils import timezone
from menu.models import MenuItem

def format_timedelta(delta):
    if not delta:
        return "N/A"
    
    total_seconds = int(delta.total_seconds())
    
    if total_seconds < 0:
        return "N/A"
    
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    seconds = total_seconds % 60
    
    parts = []
    if hours > 0:
        parts.append(f"{hours}h")
    if minutes > 0 or hours > 0:
        parts.append(f"{minutes}m")
    if seconds > 0:
        parts.append(f"{seconds}s")
    
    return " ".join(parts) if parts else "0s"


class Order(models.Model):
    STATUS_CHOICES = [
        ('REQUESTED', 'Requested'),
        ('PLACED', 'Placed'),
        ('PREPARING', 'Preparing'),
        ('READY', 'Ready'),
        ('SERVED', 'Served'),
        ('CANCELLED', 'Cancelled'),
    ]

    # ✅ NEW
    SERVICE_CHOICES = [
        ('PICKUP', 'Pickup'),
        ('TABLE', 'Table Service'),
    ]
    
    name = models.CharField(max_length=200)

    # ✅ UPDATED
    table = models.CharField(max_length=50, blank=True, null=True)

    customer = models.ForeignKey(
    'crm.Customer',
    on_delete=models.SET_NULL,
    null=True,
    blank=True,
    related_name='orders'
    )

    # ✅ NEW
    service_type = models.CharField(
        max_length=10,
        choices=SERVICE_CHOICES,
        default='PICKUP'
    )

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='REQUESTED')
    created_at = models.DateTimeField(auto_now_add=True)
    paid = models.BooleanField(default=False)

    preparing_at = models.DateTimeField(null=True, blank=True)
    ready_at = models.DateTimeField(null=True, blank=True)
    served_at = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        table_part = f" (Table {self.table})" if self.table else ""
        return f"Order {self.id} - {self.name}{table_part}"

    def save(self, *args, **kwargs):
        if self.service_type == 'PICKUP':
            self.table = None

        if self.status == 'PREPARING' and self.preparing_at is None:
            self.preparing_at = timezone.now()
        elif self.status == 'READY' and self.ready_at is None:
            self.ready_at = timezone.now()
        elif self.status == 'SERVED' and self.served_at is None:
            self.served_at = timezone.now()
        
        super().save(*args, **kwargs)

    def time_since_placed(self):
        if self.created_at:
            return format_timedelta(timezone.now() - self.created_at)
        return "N/A"
      
    def time_in_preparing(self):
        if not self.preparing_at:
            return "N/A"
        return format_timedelta((self.ready_at or timezone.now()) - self.preparing_at)

    def time_waiting_for_delivery(self):
        if not self.ready_at:
            return "N/A"
        return format_timedelta((self.served_at or timezone.now()) - self.ready_at)

    def total_time(self):
        if not self.served_at:
            return "In Progress"
        return format_timedelta(self.served_at - self.created_at)

    def is_delayed(self):
        if self.paid or self.status in ['SERVED', 'CANCELLED']:
            return False
        return (timezone.now() - self.created_at) > timedelta(minutes=30)


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    waiter_added = models.BooleanField(default=False)
    customer_approved = models.BooleanField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.menu_item.name} x{self.quantity} in Order {self.order.id}"
    
    def ready_message(self):
        if self.order.service_type == "PICKUP":
            return f"Order {self.order.id} is ready for pickup"
        return f"Order {self.order.id} is ready for table service"