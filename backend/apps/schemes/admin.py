
from django.contrib import admin, messages

from apps.eligibility.models import Eligibility
from .models import Scheme
from .notification_service import send_scheme_notifications


class EligibilityInline(admin.StackedInline):
    model = Eligibility
    extra = 1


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

    readonly_fields = ('created_at', 'updated_at')

    inlines = [EligibilityInline]

    list_per_page = 20
    date_hierarchy = 'created_at'

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)

        scheme = form.instance

        try:
            results = send_scheme_notifications(scheme, request)

            messages.success(
                request,
                (
                    f"Scheme notifications completed: "
                    f"{results['sent']} sent, "
                    f"{results['failed']} failed, "
                    f"{results['skipped']} skipped."
                )
            )

        except Exception as error:
            messages.error(
                request,
                f"Notification processing failed: {error}"
            )
