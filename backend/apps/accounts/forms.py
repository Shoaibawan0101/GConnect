
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User


class RegistrationForm(UserCreationForm):

    cnic = forms.CharField(
        max_length=13,
        min_length=13,
        label="CNIC",
        help_text="Enter your 13-digit CNIC without dashes."
    )

    email = forms.EmailField()

    full_name = forms.CharField(max_length=150)

    contact_number = forms.CharField(max_length=20)

    class Meta:
        model = User
        fields = [
            'cnic',
            'email',
            'full_name',
            'contact_number',
            'password1',
            'password2',
        ]

    def clean_cnic(self):
        cnic = self.cleaned_data['cnic']

        if not cnic.isdigit():
            raise forms.ValidationError(
                "CNIC must contain only digits."
            )

        if User.objects.filter(cnic=cnic).exists():
            raise forms.ValidationError(
                "This CNIC is already registered."
            )

        return cnic

    def save(self, commit=True):
        user = super().save(commit=False)

        user.cnic = self.cleaned_data['cnic']
        user.email = self.cleaned_data['email']
        user.full_name = self.cleaned_data['full_name']
        user.contact_number = self.cleaned_data['contact_number']

        if commit:
            user.save()

        return user

class LoginForm(forms.Form):

    cnic = forms.CharField(
        max_length=13,
        min_length=13,
        label="CNIC"
    )

    password = forms.CharField(
        label="Password",
        widget=forms.PasswordInput
    )
