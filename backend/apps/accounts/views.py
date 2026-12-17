
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.db.models import Q

from .forms import RegistrationForm, LoginForm
from apps.profiles.models import Profile
from apps.schemes.models import Scheme
from apps.eligibility.services import profile_qualifies_for_scheme


def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = RegistrationForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Your account has been created successfully. Please log in."
            )
            return redirect('login')
    else:
        form = RegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = LoginForm(request.POST)

        if form.is_valid():
            cnic = form.cleaned_data['cnic']
            password = form.cleaned_data['password']

            user = authenticate(
                request,
                username=cnic,
                password=password
            )

            if user is not None:
                login(request, user)
                return redirect('home')

            messages.error(request, "Invalid CNIC or password.")
    else:
        form = LoginForm()

    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    if request.method == 'POST':
        logout(request)
        messages.success(request, "You have logged out successfully.")

    return redirect('home')


def home_view(request):
    if not request.user.is_authenticated:
        return render(request, 'accounts/landing.html')

    try:
        profile = Profile.objects.select_related(
            'province'
        ).get(user=request.user)
    except Profile.DoesNotExist:
        profile = None

    profile_complete = profile.is_complete if profile else False
    completion_percentage = (
        profile.completion_percentage if profile else 0
    )

    eligible_schemes = []

    # Show recommendations only after profile completion.
    if profile_complete:
        schemes = Scheme.objects.filter(
            is_active=True
        ).filter(
            Q(province__is_federal=True) |
            Q(province=profile.province)
        ).select_related(
            'province',
            'category'
        ).prefetch_related(
            'eligibility_rules'
        )

        for scheme in schemes:
            if profile_qualifies_for_scheme(profile, scheme):
                eligible_schemes.append(scheme)

    context = {
        'profile': profile,
        'profile_complete': profile_complete,
        'completion_percentage': completion_percentage,
        'eligible_schemes': eligible_schemes[:3],
        'eligible_scheme_count': len(eligible_schemes),
    }

    return render(request, 'accounts/home.html', context)
