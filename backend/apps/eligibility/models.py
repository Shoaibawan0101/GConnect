
from django.db import models
from django.core.exceptions import ValidationError

from apps.schemes.models import Scheme


class Eligibility(models.Model):

    PROFESSION_CHOICES = [
        ('Student', 'Student'),
        ('Employed', 'Employed / Job Person'),
        ('Farmer', 'Farmer'),
        ('Self-employed', 'Self-employed / Business'),
        ('Unemployed', 'Unemployed'),
        ('Other', 'Other'),
    ]

    scheme = models.ForeignKey(
        Scheme,
        on_delete=models.CASCADE,
        related_name='eligibility_rules'
    )

    # Profession requirement
    profession = models.CharField(
        max_length=30,
        choices=PROFESSION_CHOICES,
        blank=True
    )

    # Age requirements
    min_age = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    max_age = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    # Education requirement
    education_level = models.CharField(
        max_length=100,
        blank=True
    )

    # Academic percentage requirements
    min_matric_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True
    )

    min_intermediate_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True
    )

    # Current GPA / CGPA requirement
    min_current_gpa = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        null=True,
        blank=True
    )

    gpa_scale = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        null=True,
        blank=True
    )

    # Monthly income requirements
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

    # Domicile requirements
    domicile_required = models.BooleanField(default=False)

    required_domicile = models.CharField(
        max_length=100,
        blank=True
    )

    # Guidance only; not automatically checked
    additional_requirements = models.TextField(blank=True)

    def clean(self):
        super().clean()

        if (
            self.min_age is not None
            and self.max_age is not None
            and self.min_age > self.max_age
        ):
            raise ValidationError(
                'Minimum age cannot be greater than maximum age.'
            )

        if (
            self.min_monthly_income is not None
            and self.max_monthly_income is not None
            and self.min_monthly_income > self.max_monthly_income
        ):
            raise ValidationError(
                'Minimum income cannot be greater than maximum income.'
            )

        if (
            self.min_matric_percentage is not None
            and not 0 <= self.min_matric_percentage <= 100
        ):
            raise ValidationError(
                'Matric percentage must be between 0 and 100.'
            )

        if (
            self.min_intermediate_percentage is not None
            and not 0 <= self.min_intermediate_percentage <= 100
        ):
            raise ValidationError(
                'Intermediate percentage must be between 0 and 100.'
            )

        if self.min_current_gpa is not None:
            if self.gpa_scale is None or self.gpa_scale <= 0:
                raise ValidationError(
                    'Enter a valid GPA scale when setting a minimum GPA.'
                )

            if self.min_current_gpa < 0 or self.min_current_gpa > self.gpa_scale:
                raise ValidationError(
                    'Minimum GPA must be between 0 and the GPA scale.'
                )

        elif self.gpa_scale is not None:
            if self.gpa_scale <= 0:
                raise ValidationError(
                    'GPA scale must be greater than zero.'
                )

    @property
    def has_criteria(self):
        """
        Return True if at least one structured eligibility
        criterion has been defined.
        """

        criteria = [
            self.profession,
            self.min_age,
            self.max_age,
            self.education_level,
            self.min_matric_percentage,
            self.min_intermediate_percentage,
            self.min_current_gpa,
            self.min_monthly_income,
            self.max_monthly_income,
            self.required_domicile,
        ]

        return (
            any(value is not None and value != '' for value in criteria)
            or self.domicile_required
        )

    def __str__(self):
        return f"Eligibility for {self.scheme.title}"
