
from django.db import models
from apps.schemes.models import Scheme


class Document(models.Model):

    scheme = models.ForeignKey(
        Scheme,
        on_delete=models.CASCADE,
        related_name='required_documents'
    )

    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    is_mandatory = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} - {self.scheme.title}"
