from django.db.models.signals import post_save
from django.dispatch import receiver

from orders.models import Order
from alerts.models import Alert

@receiver(post_save, sender=Order)
def handle_order_ready_alert(sender, instance, created, **kwargs):
    if instance.status == "READY":
        Alert.objects.get_or_create(
            order_item=instance,
            defaults={
                "message": f"Order {instance.id} is ready"
            }
        )
    else:
        Alert.objects.filter(order_item=instance).delete()