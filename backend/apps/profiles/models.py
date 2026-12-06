
from datetime import date

from django.db import models
from django.conf import settings
from apps.provinces.models import Province


class Profile(models.Model):

    EDUCATION_CHOICES = [
        ('Matric', 'Matric'),
        ('Intermediate', 'Intermediate'),
        ('Bachelor', "Bachelor's"),
        ('Master', "Master's"),
        ('MPhil', 'MPhil'),
        ('PhD', 'PhD'),
        ('Other', 'Other'),
    ]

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

    district = models.CharField(
        max_length=100,
        blank=True
    )

    domicile = models.CharField(
        max_length=100,
        blank=True
    )

    date_of_birth = models.DateField(
        null=True,
        blank=True
    )

    education = models.CharField(
        max_length=100,
        choices=EDUCATION_CHOICES,
        blank=True
    )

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

    @property
    def age(self):
        if not self.date_of_birth:
            return None

        today = date.today()

        return (
            today.year - self.date_of_birth.year
            - (
                (today.month, today.day)
                < (self.date_of_birth.month, self.date_of_birth.day)
            )
        )

    @property
    def completion_percentage(self):
        fields = [
            self.province,
            self.district,
            self.domicile,
            self.date_of_birth,
            self.education,
            self.monthly_income,
        ]

        completed = sum(
            1 for field in fields
            if field is not None and field != ''
        )

        return round((completed / len(fields)) * 100)
