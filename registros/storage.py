"""Almacenamiento privado de evidencia fotográfica."""

import os

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured, SuspiciousOperation
from django.core.files.storage import FileSystemStorage
from django.utils.deconstruct import deconstructible


@deconstructible
class PrivateCaptureStorage(FileSystemStorage):
    """Almacena evidencias localmente o en un bucket privado S3 compatible."""

    def __init__(self):
        self._external_storage = None
        if settings.DJANGO_STORAGE_BACKEND == "s3":
            try:
                from storages.backends.s3 import S3Storage
            except ImportError as exc:
                raise ImproperlyConfigured(
                    "Instala django-storages[s3] para usar almacenamiento S3."
                ) from exc
            bucket_name = os.environ.get("AWS_STORAGE_BUCKET_NAME", "").strip()
            if not bucket_name:
                raise ImproperlyConfigured("Configura AWS_STORAGE_BUCKET_NAME para usar S3.")
            self._external_storage = S3Storage(
                bucket_name=bucket_name,
                location="private",
                region_name=os.environ.get("AWS_S3_REGION_NAME") or None,
                endpoint_url=os.environ.get("AWS_S3_ENDPOINT_URL") or None,
                default_acl=None,
                querystring_auth=True,
            )
            return
        super().__init__(file_permissions_mode=0o600, directory_permissions_mode=0o700)

    @property
    def location(self):  # pylint: disable=invalid-overridden-method
        """Lee la ruta privada activa para admitir settings y temporales de test."""
        return str(settings.PRIVATE_MEDIA_ROOT)

    def url(self, name):
        """Impide las URLs públicas; servir requiere una vista autenticada."""
        raise SuspiciousOperation("Las fotografías privadas no tienen URL pública.")

    def _open(self, name, mode="rb"):
        if self._external_storage:
            return self._external_storage.open(name, mode)
        return super()._open(name, mode)

    def _save(self, name, content):
        if self._external_storage:
            return self._external_storage.save(name, content)
        return super()._save(name, content)

    def exists(self, name):
        if self._external_storage:
            return self._external_storage.exists(name)
        return super().exists(name)

    def delete(self, name):
        if self._external_storage:
            return self._external_storage.delete(name)
        return super().delete(name)
