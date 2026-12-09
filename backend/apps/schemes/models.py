
from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.provinces.models import Province
from apps.categories.models import Category


class Scheme(models.Model):

    APPLICATION_METHOD_CHOICES = [
        ('Online', 'Online'),
        ('Physical', 'Physical'),
        ('Both', 'Online and Physical'),
    ]

    STATUS_CHOICES = [
        ('Draft', 'Draft'),
        ('Upcoming', 'Upcoming'),
        ('Open', 'Open'),
        ('Closed', 'Closed'),
    ]

    title = models.CharField(max_length=200)

    description = models.TextField()

    organization = models.CharField(
        max_length=200,
        blank=True
    )

    province = models.ForeignKey(
        Province,
        on_delete=models.PROTECT,
        related_name='schemes'
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name='schemes'
    )

    eligibility_summary = models.TextField(blank=True)

    document_requirements = models.TextField(blank=True)

    contact_information = models.TextField(blank=True)

    application_method = models.CharField(
        max_length=20,
        choices=APPLICATION_METHOD_CHOICES,
        default='Online'
    )

    application_url = models.URLField(blank=True)

    start_date = models.DateField(
        null=True,
        blank=True
    )

    deadline = models.DateField(
        null=True,
        blank=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Draft'
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):

        super().clean()

        if (
            self.start_date
            and self.deadline
            and self.deadline < self.start_date
        ):
            raise ValidationError({
                'deadline': 'Deadline cannot be before the start date.'
            })

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Scheme'
        verbose_name_plural = 'Schemes'

    def __str__(self):
        return self.title
