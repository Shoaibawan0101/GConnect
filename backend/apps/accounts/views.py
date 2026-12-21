from django.shortcuts import get_object_or_404
from .email_utils import verify_email_token
from .models import User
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
            user = form.save(commit=False)
            user.email_verified = False
            user.is_active = False
            user.save()

            try:
                from .email_utils import send_verification_email
                send_verification_email(user, request)

                messages.success(
                    request,
                    "Your account has been created. Please check your email and click the verification link."
                )

            except Exception:
                user.delete()

                messages.error(
                    request,
                    "We could not send the verification email. Please try registering again later."
                )

                return redirect('register')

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

            # Check whether the account exists and is unverified.
            account = User.objects.filter(cnic=cnic).first()

            if account and not account.email_verified:
                if account.check_password(password):
                    messages.warning(
                        request,
                        "Please verify your email address before logging in. Check your inbox."
                    )
                    return redirect('login')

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
def verify_email_view(request, token):
    user_id = verify_email_token(token)

    if user_id is None:
        messages.error(
            request,
            "This verification link is invalid or has expired."
        )
        return redirect('login')

    user = get_object_or_404(User, pk=user_id)

    if user.email_verified:
        messages.info(
            request,
            "Your email address is already verified. Please log in."
        )
        return redirect('login')

    user.email_verified = True
    user.is_active = True
    user.save(update_fields=['email_verified', 'is_active'])

    messages.success(
        request,
        "Your email has been verified successfully. You can now log in."
    )

    return redirect('login')