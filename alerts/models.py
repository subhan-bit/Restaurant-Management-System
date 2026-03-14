from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.exceptions import ValidationError
from orders.models import Order

class Alert(models.Model):
    order_item = models.ForeignKey(Order, on_delete=models.CASCADE,related_name="alerts")
    message = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"Alert {self.id} - Order {self.order_item.id}"


# Create your models here.
class Waiter(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    def __str__(self):
        return self.user.username

class Table(models.Model):
    number = models.IntegerField(unique=True)
    current_waiter = models.ForeignKey(
        Waiter,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_table'
    )

    def __str__(self):
        return f"Table {self.number}"

class TableAssignemnt(models.Model):
    table = models.ForeignKey(Table, on_delete=models.CASCADE)
    waiter = models.ForeignKey(Waiter, on_delete=models.CASCADE)

    started_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)

    def clean(self):
        if self.ended_at is None:
            active = TableAssignemnt.objects.filter(
                table=self.table,
                ended_at__isnull=True
            ).exclude(pk=self.pk)

            if active.exists():
                raise ValidationError(
                    f"{self.table} already has an active waiter assigned."
                )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["table"],
                condition=models.Q(ended_at__isnull=True),
                name="one_active_waiter_per_table"
            )
        ]

    def close(self):
        self.ended_at = timezone.now()
        self.save()

    def __str__(self):
        return f"{self.waiter} → {self.table}"
    
class WaiterCall(models.Model):
    table_number = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_resolved = models.BooleanField(default=False)

    def __str__(self):
        return f"Table {self.table_number} - {self.created_at}"