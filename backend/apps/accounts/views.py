
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages

from .forms import RegistrationForm, LoginForm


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

    return render(
        request,
        'accounts/register.html',
        {'form': form}
    )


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

            messages.error(
                request,
                "Invalid CNIC or password."
            )

    else:
        form = LoginForm()

    return render(
        request,
        'accounts/login.html',
        {'form': form}
    )


def logout_view(request):

    if request.method == 'POST':
        logout(request)
        messages.success(request, "You have logged out successfully.")

    return redirect('login')
def home_view(request):

    if not request.user.is_authenticated:
        return redirect('login')

    return render(
        request,
        'accounts/home.html'
    )