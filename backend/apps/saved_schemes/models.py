
from django.db import models
from django.conf import settings
from django.utils import timezone

from apps.schemes.models import Scheme


class SavedScheme(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='saved_schemes'
    )

    scheme = models.ForeignKey(
        Scheme,
        on_delete=models.CASCADE,
        related_name='saved_by_users'
    )

    saved_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-saved_at']
        verbose_name = 'Saved Scheme'
        verbose_name_plural = 'Saved Schemes'

        constraints = [
            models.UniqueConstraint(
                fields=['user', 'scheme'],
                name='unique_user_saved_scheme'
            )
        ]

    def __str__(self):
        return f"{self.user} - {self.scheme.title}"
