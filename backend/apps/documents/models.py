
from django.db import models
from django.core.validators import FileExtensionValidator
from django.core.exceptions import ValidationError

from apps.schemes.models import Scheme


def validate_document_file_size(value):
    max_size = 5 * 1024 * 1024  # 5 MB

    if value.size > max_size:
        raise ValidationError("File size cannot exceed 5 MB.")


class Document(models.Model):

    scheme = models.ForeignKey(
        Scheme,
        on_delete=models.CASCADE,
        related_name='required_documents'
    )

    name = models.CharField(max_length=150)

    description = models.TextField(blank=True)

    is_mandatory = models.BooleanField(default=True)

    attachment = models.FileField(
        upload_to='scheme_documents/',
        blank=True,
        null=True,
        validators=[
            FileExtensionValidator(allowed_extensions=['pdf']),
            validate_document_file_size,
        ]
    )

    def __str__(self):
        return f"{self.name} - {self.scheme.title}"
