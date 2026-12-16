
from django.contrib import admin
from .models import Eligibility


@admin.register(Eligibility)
class EligibilityAdmin(admin.ModelAdmin):

    list_display = (
        'scheme',
        'profession',
        'min_age',
        'max_age',
        'education_level',
    )

    search_fields = (
        'scheme__title',
        'education_level',
        'required_domicile',
    )

    list_filter = (
        'profession',
        'domicile_required',
    )

    fieldsets = (
        ('Scheme', {
            'fields': ('scheme',)
        }),

        ('Profession and Age', {
            'fields': (
                'profession',
                'min_age',
                'max_age',
            )
        }),

        ('Education Requirements', {
            'fields': (
                'education_level',
                'min_matric_percentage',
                'min_intermediate_percentage',
                'min_current_gpa',
                'gpa_scale',
            )
        }),

        ('Income Requirements', {
            'fields': (
                'min_monthly_income',
                'max_monthly_income',
            )
        }),

        ('Domicile Requirements', {
            'fields': (
                'domicile_required',
                'required_domicile',
            )
        }),

        ('Additional Guidance', {
            'fields': ('additional_requirements',)
        }),
    )
