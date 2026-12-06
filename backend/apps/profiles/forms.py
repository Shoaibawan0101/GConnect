from datetime import date
from django import forms
from .models import Profile


class ProfileForm(forms.ModelForm):

    class Meta:
        model = Profile

        fields = [
            'province',
            'district',
            'domicile',
            'date_of_birth',
            'education',
            'monthly_income',
        ]

        widgets = {
            'date_of_birth': forms.DateInput(
                attrs={'type': 'date'}
            ),

            'monthly_income': forms.NumberInput(
                attrs={
                    'min': '0',
                    'step': '0.01',
                    'placeholder': 'Enter monthly family income'
                }
            ),

            'district': forms.TextInput(
                attrs={'placeholder': 'Enter your district'}
            ),

            'domicile': forms.TextInput(
                attrs={'placeholder': 'Enter domicile'}
            ),
        }

    def clean_date_of_birth(self):
        dob = self.cleaned_data.get('date_of_birth')

        if dob and dob > date.today():
            raise forms.ValidationError(
                "Date of birth cannot be in the future."
            )

        return dob

    def clean_monthly_income(self):
        income = self.cleaned_data.get('monthly_income')

        if income is not None and income < 0:
            raise forms.ValidationError(
                "Monthly income cannot be negative."
            )

        return income
