from datetime import timedelta
from django.db import models
from django.utils import timezone
from menu.models import MenuItem

def format_timedelta(delta):
    """Format timedelta object to string like '10m 5s' or '2h 30m'"""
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
    if minutes > 0 or hours > 0:  # Show minutes even if 0 when there are hours
        parts.append(f"{minutes}m")
    if seconds > 0:  # Only show seconds if less than an hour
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
    
    name = models.CharField(max_length=200)
    table = models.CharField(max_length=50)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='REQUESTED')
    created_at = models.DateTimeField(auto_now_add=True)
    
    paid = models.BooleanField(default=False)

    #Fields for time tracking
    preparing_at = models.DateTimeField(null=True, blank=True)
    ready_at = models.DateTimeField(null=True, blank=True)
    served_at = models.DateTimeField(null=True, blank=True)
    
    def __str__(self) -> str:
        return f"Order {self.id} - {self.name} (Table {self.table})"
    
    def save(self, *args, **kwargs):
        #*****
        # Update time tracking fields based on status changes
        if self.status == 'PREPARING' and self.preparing_at is None:
            self.preparing_at = timezone.now()
        elif self.status == 'READY' and self.ready_at is None:
            self.ready_at = timezone.now()
        elif self.status == 'SERVED' and self.served_at is None:
            self.served_at = timezone.now()
        
        super().save(*args, **kwargs)


    def time_since_placed(self):
        #Calculate time since placed
        if self.created_at:
            delta = timezone.now() - self.created_at
            return format_timedelta(delta)
        return "N/A"
      
    def time_in_preparing(self):
        #Calculate time spent prepating
        if not self.preparing_at:
            return "N/A"
        
        end_time = self.ready_at or timezone.now()
        delta = end_time - self.preparing_at
        return format_timedelta(delta)

    def time_waiting_for_delivery(self):
        #Calculate time order has been ready but not serverd

        if not self.ready_at:
            return "N/A"
        end_time = self.served_at or timezone.now()
        delta = end_time - self.ready_at
        return format_timedelta(delta)

    def total_time(self):
        #Calculate total time from placed to served
        if not self.served_at:
            return "In Progress"
        delta = self.served_at - self.created_at
        return format_timedelta(delta)

    def is_delayed(self):
        # Check if the order is delayed (>30 minutes)
        if self.paid or self.status in ['SERVED', 'CANCELLED']:
            return False
        elapsed_time = timezone.now() - self.created_at
        return elapsed_time > timedelta(minutes=30)
    


class OrderItem(models.Model):
    """Represents a single menu item within an order"""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    
    def __str__(self) -> str:
        return f"{self.menu_item.name} x{self.quantity} in Order {self.order.id}"