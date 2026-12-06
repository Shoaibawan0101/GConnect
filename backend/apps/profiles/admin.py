
from django.contrib import admin
from .models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'province',
        'district',
        'education',
        'monthly_income',
        'created_at',
    )

    list_filter = (
        'province',
        'education',
    )

    search_fields = (
        'user__cnic',
        'user__email',
        'user__full_name',
        'district',
        'domicile',
    )

    readonly_fields = (
        'created_at',
        'updated_at',
    )
