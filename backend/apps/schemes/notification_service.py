
from django.conf import settings
from django.core.mail import EmailMessage, mailers
from django.db import IntegrityError, transaction
from django.urls import reverse
from django.utils import timezone

from apps.profiles.models import Profile
from apps.eligibility.services import profile_qualifies_for_scheme
from .models import SchemeNotification


def send_scheme_notifications(scheme, request):
    """
    Send a notification to verified users whose profiles
    qualify for this scheme.
    """

    if not scheme.is_active or scheme.status not in ('Open', 'Upcoming'):
        return {'sent': 0, 'failed': 0, 'skipped': 0}

    profiles = Profile.objects.select_related(
        'user',
        'province'
    ).filter(
        user__is_active=True,
        user__email_verified=True,
        province__isnull=False
    )

    # Provincial schemes are restricted to that province.
    # Federal schemes can match users from every province.
    if not scheme.province.is_federal:
        profiles = profiles.filter(province=scheme.province)

    scheme_url = request.build_absolute_uri(
        reverse('scheme_detail', kwargs={'scheme_id': scheme.pk})
    )

    results = {'sent': 0, 'failed': 0, 'skipped': 0}

    for profile in profiles.iterator():

        if not profile.is_complete:
            results['skipped'] += 1
            continue

        if not profile_qualifies_for_scheme(profile, scheme):
            results['skipped'] += 1
            continue

        try:
            with transaction.atomic():
                notification = SchemeNotification.objects.create(
                    scheme=scheme,
                    user=profile.user,
                    status='Pending'
                )
        except IntegrityError:
            # This user has already received or been queued
            # for this scheme.
            results['skipped'] += 1
            continue

        try:
            email = EmailMessage(
                subject=f'New Scheme Matching Your Profile: {scheme.title}',
                body=(
                    f'Hello {profile.user.full_name},\n\n'
                    'A new government scheme matching your profile '
                    'is available on GConnect.\n\n'
                    f'Scheme: {scheme.title}\n'
                    f'Organization: {scheme.organization}\n'
                    f'Province: {scheme.province.name}\n'
                    f'Status: {scheme.status}\n\n'
                    'View scheme details:\n'
                    f'{scheme_url}\n\n'
                    'Please review the eligibility requirements and '
                    'official application instructions.\n\n'
                    'Regards,\nGConnect Team'
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[profile.user.email],
                connection=mailers['default'],
            )

            email.send(fail_silently=False)

            notification.status = 'Sent'
            notification.sent_at = timezone.now()
            notification.save(update_fields=['status', 'sent_at'])

            results['sent'] += 1

        except Exception as error:
            notification.status = 'Failed'
            notification.error_message = str(error)[:1000]
            notification.save(
                update_fields=['status', 'error_message']
            )

            results['failed'] += 1

    return results
