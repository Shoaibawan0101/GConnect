
from datetime import date

from django.db import models
from django.conf import settings
from apps.provinces.models import Province


class Profile(models.Model):

    PROFESSION_CHOICES = [
        ('Student', 'Student'),
        ('Employed', 'Employed / Job Person'),
        ('Farmer', 'Farmer'),
        ('Self-employed', 'Self-employed / Business'),
        ('Unemployed', 'Unemployed'),
        ('Other', 'Other'),
    ]

    EDUCATION_STATUS_CHOICES = [
        ('Educated', 'Educated'),
        ('Non-educated', 'Non-educated'),
    ]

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

    monthly_income = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True
    )

    # Profession information

    profession = models.CharField(
        max_length=30,
        choices=PROFESSION_CHOICES,
        blank=True,
        default=''
    )

    education_status = models.CharField(
        max_length=20,
        choices=EDUCATION_STATUS_CHOICES,
        blank=True,
        default=''
    )

    # Education information

    education = models.CharField(
        max_length=100,
        choices=EDUCATION_CHOICES,
        blank=True
    )

    institution_name = models.CharField(
        max_length=200,
        blank=True,
        default=''
    )

    program_name = models.CharField(
        max_length=200,
        blank=True,
        default=''
    )

    current_year_semester = models.CharField(
        max_length=50,
        blank=True,
        default=''
    )

    # Matric marks

    matric_obtained_marks = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True
    )

    matric_total_marks = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True
    )

    # Intermediate marks

    intermediate_obtained_marks = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True
    )

    intermediate_total_marks = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True
    )

    # Current degree GPA / CGPA

    current_gpa = models.DecimalField(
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
    def matric_percentage(self):
        if (
            self.matric_obtained_marks is None
            or not self.matric_total_marks
        ):
            return None

        return round(
            (self.matric_obtained_marks / self.matric_total_marks) * 100,
            2
        )

    @property
    def intermediate_percentage(self):
        if (
            self.intermediate_obtained_marks is None
            or not self.intermediate_total_marks
        ):
            return None

        return round(
            (self.intermediate_obtained_marks / self.intermediate_total_marks) * 100,
            2
        )

    @property
    def is_complete(self):
        """Check whether all required profile details are provided."""

        basic_fields = [
            self.province,
            self.district,
            self.domicile,
            self.date_of_birth,
            self.monthly_income,
            self.profession,
        ]

        if not all(
            value is not None and value != ''
            for value in basic_fields
        ):
            return False

        if self.profession == 'Student':
            required_fields = [
                self.education,
                self.institution_name,
                self.program_name,
                self.current_year_semester,
            ]

            return all(
                value is not None and value != ''
                for value in required_fields
            )

        if self.profession:
            if not self.education_status:
                return False

            if self.education_status == 'Educated':
                return bool(self.education)

            if self.education_status == 'Non-educated':
                return True

        return False

    @property
    def completion_percentage(self):
        """Calculate profile completion percentage."""

        required_fields = [
            self.province,
            self.district,
            self.domicile,
            self.date_of_birth,
            self.monthly_income,
            self.profession,
        ]

        if self.profession == 'Student':
            required_fields.extend([
                self.education,
                self.institution_name,
                self.program_name,
                self.current_year_semester,
            ])

        elif self.profession:
            required_fields.append(self.education_status)

            if self.education_status == 'Educated':
                required_fields.append(self.education)

        completed = sum(
            1 for value in required_fields
            if value is not None and value != ''
        )

        return round(
            (completed / len(required_fields)) * 100
        )
