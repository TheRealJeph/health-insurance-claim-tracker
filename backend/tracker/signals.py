import logging

from django.db import transaction
from django.db.models.signals import post_delete
from django.dispatch import receiver

from tracker.models import ClaimDocument


logger = logging.getLogger(__name__)


@receiver(post_delete, sender=ClaimDocument)
def delete_claim_document_file(sender, instance, **kwargs):
    if not instance.file:
        return

    storage = instance.file.storage
    file_name = instance.file.name

    if not file_name:
        return

    def delete_file():
        try:
            storage.delete(file_name)
        except Exception:
            logger.exception(
                "Failed to delete physical claim document: %s",
                file_name,
            )

    transaction.on_commit(delete_file)