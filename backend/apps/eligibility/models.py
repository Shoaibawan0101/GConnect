
from django.db import models
from apps.schemes.models import Scheme


class Eligibility(models.Model):

    scheme = models.ForeignKey(
        Scheme,
        on_delete=models.CASCADE,
        related_name='eligibility_rules'
    )

    min_age = models.PositiveIntegerField(null=True, blank=True)
    max_age = models.PositiveIntegerField(null=True, blank=True)

    education_level = models.CharField(max_length=100, blank=True)

    min_monthly_income = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True
    )

    max_monthly_income = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True
    )

    domicile_required = models.BooleanField(default=False)
    additional_requirements = models.TextField(blank=True)

    def __str__(self):
        return f"Eligibility for {self.scheme.title}"
