
from django.contrib import admin
from .models import SavedScheme


@admin.register(SavedScheme)
class SavedSchemeAdmin(admin.ModelAdmin):

    list_display = ('user', 'scheme', 'saved_at')
    search_fields = (
        'user__full_name',
        'user__cnic',
        'scheme__title',
    )
    list_filter = ('saved_at',)
    readonly_fields = ('saved_at',)
