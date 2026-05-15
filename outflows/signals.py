import logging

from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Outflow
from service.notify import Notify


logger = logging.getLogger(__name__)


@receiver(post_save, sender=Outflow)
def update_product_quantity(sender, instance, created, **kwargs):
    if created:
        if instance.quantity > 0:
            product = instance.product
            product.quantity -= instance.quantity
            product.save()

@receiver(post_save, sender=Outflow)
def send_outflow_event(sender, instance, **kwargs):
    notify = Notify()
    data = {
        'event_type': 'outflow_created',
        'product_id': instance.product.title,
        'product_sale_price': float(instance.product.selling_price),
        'product_cost_price': float(instance.product.cost_price),
        'outflow_quantity': float(instance.quantity),
        'timestamp': instance.created_at.isoformat(),
    }
    try:
        notify.send_event(data)
    except Exception as exc:
        # Garantir que falhas de notificação não quebrem a criação do outflow
        logger.exception("Falha ao notificar webhook: %s", exc)