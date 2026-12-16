
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import Http404

from .models import Scheme
from apps.profiles.models import Profile
from apps.categories.models import Category
from apps.eligibility.services import profile_qualifies_for_scheme


def profile_completion_required(request):
    """
    Return the profile completion page if the user's profile
    does not exist or is incomplete.
    """
    try:
        profile = Profile.objects.get(user=request.user)
    except Profile.DoesNotExist:
        profile = None

    if profile is None or not profile.is_complete:
        return render(
            request,
            'schemes/profile_incomplete.html',
            {'profile': profile}
        )

    return None


@login_required
def scheme_list(request):

    # Step 1: Check profile completion
    gate_response = profile_completion_required(request)

    if gate_response:
        return gate_response

    profile = Profile.objects.get(user=request.user)
    user_province = profile.province

    # Step 2: Get active schemes and their eligibility rules
    schemes = Scheme.objects.filter(
        is_active=True
    ).select_related(
        'province',
        'category'
    ).prefetch_related(
        'eligibility_rules'
    )

    # Step 3: Show Federal schemes and user's province only
    if user_province:
        schemes = schemes.filter(
            Q(province__is_federal=True) |
            Q(province=user_province)
        )
    else:
        schemes = schemes.filter(
            province__is_federal=True
        )

    # Step 4: Keyword search
    search_query = request.GET.get('q', '').strip()

    if search_query:
        schemes = schemes.filter(
            Q(title__icontains=search_query) |
            Q(organization__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    # Step 5: Category filter
    category_id = request.GET.get('category', '')

    if category_id.isdigit():
        schemes = schemes.filter(
            category_id=int(category_id)
        )

    # Step 6: Keep only schemes the user qualifies for
    eligible_schemes = []

    for scheme in schemes:
        if profile_qualifies_for_scheme(profile, scheme):
            eligible_schemes.append(scheme)

    # Step 7: Active categories for filter dropdown
    categories = Category.objects.filter(
        is_active=True
    ).order_by('name')

    context = {
        'schemes': eligible_schemes,
        'categories': categories,
        'search_query': search_query,
        'selected_category': category_id,
        'user_province': user_province,
    }

    return render(
        request,
        'schemes/scheme_list.html',
        context
    )


@login_required
def scheme_detail(request, scheme_id):

    # Step 1: Check profile completion
    gate_response = profile_completion_required(request)

    if gate_response:
        return gate_response

    profile = Profile.objects.get(user=request.user)
    user_province = profile.province

    # Step 2: Get active schemes
    schemes = Scheme.objects.filter(
        is_active=True
    ).select_related(
        'province',
        'category'
    ).prefetch_related(
        'eligibility_rules'
    )

    # Step 3: Restrict to Federal and user's province
    if user_province:
        schemes = schemes.filter(
            Q(province__is_federal=True) |
            Q(province=user_province)
        )
    else:
        schemes = schemes.filter(
            province__is_federal=True
        )

    # Step 4: Find requested scheme
    scheme = get_object_or_404(
        schemes,
        id=scheme_id
    )

    # Step 5: Verify eligibility before showing details
    if not profile_qualifies_for_scheme(profile, scheme):
        raise Http404("Scheme not found.")

    # Step 6: Get required documents
    documents = scheme.required_documents.all()

    context = {
        'scheme': scheme,
        'documents': documents,
    }

    return render(
        request,
        'schemes/scheme_detail.html',
        context
    )
