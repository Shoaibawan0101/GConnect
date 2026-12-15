
from django.contrib import admin
from .models import Document


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'scheme',
        'is_mandatory',
    )

    list_filter = (
        'is_mandatory',
        'scheme',
    )

    search_fields = (
        'name',
        'description',
        'scheme__title',
    )

    list_per_page = 20
