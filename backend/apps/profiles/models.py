
from django.db import models
from django.conf import settings
from apps.provinces.models import Province


class Profile(models.Model):

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profile'
    )

    province = models.ForeignKey(
        Province,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    district = models.CharField(max_length=100, blank=True)
    domicile = models.CharField(max_length=100, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    education = models.CharField(max_length=100, blank=True)
    monthly_income = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.cnic} Profile"
