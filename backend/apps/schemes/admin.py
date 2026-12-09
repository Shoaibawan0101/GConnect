
from django.contrib import admin
from .models import Scheme


@admin.register(Scheme)
class SchemeAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'organization',
        'province',
        'category',
        'status',
        'application_method',
        'deadline',
        'is_active',
    )

    list_filter = (
        'province',
        'category',
        'status',
        'application_method',
        'is_active',
    )

    search_fields = (
        'title',
        'organization',
        'description',
        'eligibility_summary',
    )

    readonly_fields = (
        'created_at',
        'updated_at',
    )

    list_per_page = 20

    date_hierarchy = 'created_at'
