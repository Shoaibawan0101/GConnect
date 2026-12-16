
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
            'monthly_income',
            'profession',
            'education_status',
            'education',
            'institution_name',
            'program_name',
            'current_year_semester',
            'matric_obtained_marks',
            'matric_total_marks',
            'intermediate_obtained_marks',
            'intermediate_total_marks',
            'current_gpa',
            'gpa_scale',
        ]

        widgets = {
            'date_of_birth': forms.DateInput(
                attrs={'type': 'date'}
            ),
            'monthly_income': forms.NumberInput(
                attrs={'min': '0', 'step': '0.01'}
            ),
            'matric_obtained_marks': forms.NumberInput(
                attrs={'min': '0', 'step': '0.01'}
            ),
            'matric_total_marks': forms.NumberInput(
                attrs={'min': '0.01', 'step': '0.01'}
            ),
            'intermediate_obtained_marks': forms.NumberInput(
                attrs={'min': '0', 'step': '0.01'}
            ),
            'intermediate_total_marks': forms.NumberInput(
                attrs={'min': '0.01', 'step': '0.01'}
            ),
            'current_gpa': forms.NumberInput(
                attrs={'min': '0', 'step': '0.01'}
            ),
            'gpa_scale': forms.NumberInput(
                attrs={'min': '0.01', 'step': '0.01'}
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

    def clean(self):
        cleaned_data = super().clean()

        profession = cleaned_data.get('profession')
        education_status = cleaned_data.get('education_status')

        # Fields that should not apply to non-students
        student_fields = [
            'institution_name',
            'program_name',
            'current_year_semester',
            'current_gpa',
            'gpa_scale',
        ]

        # Student-specific rules
        if profession == 'Student':

         cleaned_data['education_status'] = ''

         if not cleaned_data.get('current_year_semester'):
          self.add_error(
            'current_year_semester',
            'Please enter your current year or semester.'
         )
         if not cleaned_data.get('institution_name'):
                self.add_error(
                    'institution_name',
                    'Please enter your institution name.'
                )

         if not cleaned_data.get('program_name'):
                self.add_error(
                    'program_name',
                    'Please enter your degree or program.'
                )

        # Non-student rules
        elif profession:

            for field in student_fields:
                cleaned_data[field] = None if field in [
                    'current_gpa', 'gpa_scale'
                ] else ''

            if not education_status:
                self.add_error(
                    'education_status',
                    'Please select your education status.'
                )

            elif education_status == 'Non-educated':

                cleaned_data['education'] = ''

                for field in [
                    'matric_obtained_marks',
                    'matric_total_marks',
                    'intermediate_obtained_marks',
                    'intermediate_total_marks',
                ]:
                    cleaned_data[field] = None

            elif education_status == 'Educated':

                if not cleaned_data.get('education'):
                    self.add_error(
                        'education',
                        'Please select your highest education level.'
                    )

        # No profession selected: remove conditional information
        else:
            cleaned_data['education_status'] = ''
            cleaned_data['education'] = ''

            for field in student_fields:
                cleaned_data[field] = None if field in [
                    'current_gpa', 'gpa_scale'
                ] else ''

            for field in [
                'matric_obtained_marks',
                'matric_total_marks',
                'intermediate_obtained_marks',
                'intermediate_total_marks',
            ]:
                cleaned_data[field] = None

        # Validate Matric marks
        self.validate_marks(
            'matric_obtained_marks',
            'matric_total_marks'
        )

        # Validate Intermediate marks
        self.validate_marks(
            'intermediate_obtained_marks',
            'intermediate_total_marks'
        )

        # Validate GPA
        current_gpa = cleaned_data.get('current_gpa')
        gpa_scale = cleaned_data.get('gpa_scale')

        if current_gpa is not None and gpa_scale is None:
            self.add_error(
                'gpa_scale',
                'Please enter the GPA scale.'
            )

        if gpa_scale is not None and current_gpa is None:
            self.add_error(
                'current_gpa',
                'Please enter your GPA.'
            )

        if current_gpa is not None and gpa_scale is not None:

            if (
                gpa_scale <= 0
                or current_gpa < 0
                or current_gpa > gpa_scale
            ):
                self.add_error(
                    'current_gpa',
                    'GPA must be between zero and the GPA scale.'
                )

        return cleaned_data

    def validate_marks(self, obtained_field, total_field):

        obtained = self.cleaned_data.get(obtained_field)
        total = self.cleaned_data.get(total_field)

        if obtained is not None and total is None:
            self.add_error(
                total_field,
                'Please enter total marks.'
            )

        if total is not None and obtained is None:
            self.add_error(
                obtained_field,
                'Please enter obtained marks.'
            )

        if obtained is not None and total is not None:

            if total <= 0:
                self.add_error(
                    total_field,
                    'Total marks must be greater than zero.'
                )

            elif obtained < 0 or obtained > total:
                self.add_error(
                    obtained_field,
                    'Obtained marks cannot exceed total marks.'
                )
