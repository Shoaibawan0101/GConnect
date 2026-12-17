
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.db.models import Q

from .models import SavedScheme
from apps.schemes.models import Scheme
from apps.profiles.models import Profile
from apps.eligibility.services import profile_qualifies_for_scheme


def get_user_profile(request):
    try:
        profile = Profile.objects.get(user=request.user)
    except Profile.DoesNotExist:
        profile = None

    if profile is None or not profile.is_complete:
        return None

    return profile


def get_accessible_schemes(profile):
    schemes = Scheme.objects.filter(
        is_active=True
    ).select_related(
        'province',
        'category'
    ).prefetch_related(
        'eligibility_rules'
    )

    if profile.province:
        schemes = schemes.filter(
            Q(province__is_federal=True) |
            Q(province=profile.province)
        )
    else:
        schemes = schemes.filter(
            province__is_federal=True
        )

    return [
        scheme for scheme in schemes
        if profile_qualifies_for_scheme(profile, scheme)
    ]


@login_required
def saved_scheme_list(request):
    profile = get_user_profile(request)

    if profile is None:
        return render(
            request,
            'schemes/profile_incomplete.html',
            {'profile': profile}
        )

    accessible_schemes = get_accessible_schemes(profile)
    accessible_ids = [scheme.id for scheme in accessible_schemes]

    saved_schemes = SavedScheme.objects.filter(
        user=request.user,
        scheme_id__in=accessible_ids
    ).select_related(
        'scheme',
        'scheme__province',
        'scheme__category'
    )

    return render(
        request,
        'saved_schemes/saved_scheme_list.html',
        {'saved_schemes': saved_schemes}
    )


@login_required
@require_POST
def save_scheme(request, scheme_id):
    profile = get_user_profile(request)

    if profile is None:
        return render(
            request,
            'schemes/profile_incomplete.html',
            {'profile': profile}
        )

    accessible_schemes = get_accessible_schemes(profile)

    scheme = get_object_or_404(
        Scheme,
        id=scheme_id
    )

    if scheme not in accessible_schemes:
        messages.error(
            request,
            "You cannot save this scheme because it is unavailable or you are not eligible."
        )
        return redirect('scheme_list')

    saved_scheme, created = SavedScheme.objects.get_or_create(
        user=request.user,
        scheme=scheme
    )

    if created:
        messages.success(request, "Scheme saved successfully.")
    else:
        messages.info(request, "This scheme is already in your saved list.")

    return redirect('scheme_detail', scheme_id=scheme.id)


@login_required
@require_POST
def remove_saved_scheme(request, saved_scheme_id):
    saved_scheme = get_object_or_404(
        SavedScheme,
        id=saved_scheme_id,
        user=request.user
    )

    saved_scheme.delete()

    messages.success(request, "Scheme removed from your saved list.")

    return redirect('saved_scheme_list')
