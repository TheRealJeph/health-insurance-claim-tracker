
from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.utils.deconstruct import deconstructible


@deconstructible
class PrivateDocumentStorage(FileSystemStorage):

    def __init__(self, *args, **kwargs):
        kwargs.setdefault(
            "location",
            settings.BASE_DIR / "private_media"
        )
        super().__init__(*args, **kwargs)

    def url(self, name):
        raise ValueError(
            "Private documents cannot be accessed through public URLs."
        )
