from django.db import models
from django.utils import timezone # For time tracking
from menu.models import MenuItem


class Order(models.Model):
    STATUS_CHOICES = [
        ('PLACED', 'Placed'),
        ('PREPARING', 'Preparing'),
        ('READY', 'Ready'),
        ('SERVED', 'Served'),
        ('CANCELLED', 'Cancelled'),
    ]
    
    menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    table = models.CharField(max_length=50)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PLACED')
    created_at = models.DateTimeField(auto_now_add=True)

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


    # def time_since_placed(self):
    # def time_since_placed(self):
    # def time_in_preparing(self):
    # def time_waiting_for_delivery(self):
    # def total_time(self):
    # def is_delayed(self):
