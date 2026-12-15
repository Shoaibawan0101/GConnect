
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Q

from .models import Scheme
from apps.profiles.models import Profile
from apps.categories.models import Category


@login_required
def scheme_list(request):

    # Get the user's province from their profile
    try:
        profile = Profile.objects.get(user=request.user)
        user_province = profile.province
    except Profile.DoesNotExist:
        user_province = None

    # Start with active schemes
    schemes = Scheme.objects.filter(
        is_active=True
    ).select_related(
        'province',
        'category'
    )

    # Show Federal schemes and the user's province only
    if user_province:
        schemes = schemes.filter(
            Q(province__is_federal=True) |
            Q(province=user_province)
        )
    else:
        schemes = schemes.filter(
            province__is_federal=True
        )

    # Keyword search
    search_query = request.GET.get('q', '').strip()

    if search_query:
        schemes = schemes.filter(
            Q(title__icontains=search_query) |
            Q(organization__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    # Category filter
    category_id = request.GET.get('category', '')

    if category_id.isdigit():
        schemes = schemes.filter(
            category_id=int(category_id)
        )

    # Active categories for the filter dropdown
    categories = Category.objects.filter(
        is_active=True
    ).order_by('name')

    context = {
        'schemes': schemes,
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

    try:
        profile = Profile.objects.get(user=request.user)
        user_province = profile.province
    except Profile.DoesNotExist:
        user_province = None

    schemes = Scheme.objects.filter(
        is_active=True
    ).select_related(
        'province',
        'category'
    )

    if user_province:
        schemes = schemes.filter(
            Q(province__is_federal=True) |
            Q(province=user_province)
        )
    else:
        schemes = schemes.filter(
            province__is_federal=True
        )

    scheme = get_object_or_404(
        schemes,
        id=scheme_id
    )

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
