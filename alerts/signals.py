from django.db.models.signals import post_save
from django.dispatch import receiver

from orders.models import Order
from alerts.models import Alert, HelpRequest


@receiver(post_save, sender=Order)
def handle_order_ready_alert(sender, instance, created, **kwargs):
    if instance.status == "READY":
        Alert.objects.get_or_create(
            order_item=instance,
            message=f"Order {instance.id} is ready"
        )
    else:
        Alert.objects.filter(
            order_item=instance,
            message__contains="is ready"
        ).delete()


@receiver(post_save, sender=HelpRequest)
def handle_help_alert(sender, instance, created, **kwargs):
    if created:
        Alert.objects.get_or_create(
            waiter=instance.waiter,
            order_item=instance.order_item,
            help_requested=True,
            message=f"Customer at Order {instance.order_item.id} needs assistance."
        )