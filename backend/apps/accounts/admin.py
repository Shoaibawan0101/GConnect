from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):

    ordering = ('cnic',)

    list_display = (
        'cnic',
        'full_name',
        'email',
        'contact_number',
        'is_staff',
        'is_active',
    )

    search_fields = ('cnic', 'full_name', 'email')

    fieldsets = (
        (None, {'fields': ('cnic', 'password')}),
        ('Personal Information', {
            'fields': ('full_name', 'email', 'contact_number')
        }),
        ('Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')
        }),
        ('Important Dates', {'fields': ('last_login', 'date_joined')}),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'cnic',
                'email',
                'full_name',
                'contact_number',
                'password',
                'is_staff',
                'is_superuser',
            ),
        }),
    )