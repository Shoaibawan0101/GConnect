
from datetime import date
from django.test import TestCase
from django.contrib.auth import get_user_model

from apps.profiles.models import Profile
from apps.provinces.models import Province
from apps.categories.models import Category
from apps.schemes.models import Scheme
from apps.eligibility.models import Eligibility
from apps.eligibility.services import (
    is_eligible,
    profile_qualifies_for_scheme,
)


User = get_user_model()


class EligibilityServiceTests(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            cnic='1234567890123',
            email='eligibility@example.com',
            full_name='Eligibility Test User',
            contact_number='03001234567',
            password='TestPass123!'
        )

        self.punjab = Province.objects.create(
            name='Punjab',
            code='PUN'
        )

        self.category = Category.objects.create(
            name='Scholarships'
        )

        self.profile = Profile.objects.create(
            user=self.user,
            province=self.punjab,
            district='Lahore',
            domicile='Punjab',
            date_of_birth=date(2003, 5, 15),
            monthly_income=30000,
            profession='Student',
            education='Bachelor',
            institution_name='Test University',
            program_name='BS Computer Science',
            current_year_semester='5th Semester',
            matric_obtained_marks=900,
            matric_total_marks=1100,
            intermediate_obtained_marks=950,
            intermediate_total_marks=1100,
            current_gpa=3.40,
            gpa_scale=4.00
        )

        self.scheme = Scheme.objects.create(
            title='Test Scholarship',
            description='Test scholarship',
            province=self.punjab,
            category=self.category,
            is_active=True
        )

    def create_rule(self, **kwargs):
        return Eligibility.objects.create(
            scheme=self.scheme,
            **kwargs
        )

    # -----------------------------------------
    # 1. AGE TESTS
    # -----------------------------------------

    def test_age_requirement_passes(self):
        rule = self.create_rule(
            min_age=18,
            max_age=25
        )

        self.assertTrue(is_eligible(self.profile, rule))

    def test_age_requirement_fails(self):
        rule = self.create_rule(
            min_age=24
        )

        self.assertFalse(is_eligible(self.profile, rule))

    # -----------------------------------------
    # 2. PROFESSION TESTS
    # -----------------------------------------

    def test_profession_requirement_passes(self):
        rule = self.create_rule(
            profession='Student'
        )

        self.assertTrue(is_eligible(self.profile, rule))

    def test_profession_requirement_fails(self):
        rule = self.create_rule(
            profession='Farmer'
        )

        self.assertFalse(is_eligible(self.profile, rule))

    # -----------------------------------------
    # 3. EDUCATION TESTS
    # -----------------------------------------

    def test_education_requirement_passes(self):
        rule = self.create_rule(
            education_level='Bachelor'
        )

        self.assertTrue(is_eligible(self.profile, rule))

    def test_education_requirement_fails(self):
        rule = self.create_rule(
            education_level='Master'
        )

        self.assertFalse(is_eligible(self.profile, rule))

    # -----------------------------------------
    # 4. MONTHLY INCOME TESTS
    # -----------------------------------------

    def test_income_requirement_passes(self):
        rule = self.create_rule(
            min_monthly_income=20000,
            max_monthly_income=40000
        )

        self.assertTrue(is_eligible(self.profile, rule))

    def test_income_requirement_fails(self):
        rule = self.create_rule(
            max_monthly_income=20000
        )

        self.assertFalse(is_eligible(self.profile, rule))

    # -----------------------------------------
    # 5. DOMICILE TESTS
    # -----------------------------------------

    def test_domicile_requirement_passes(self):
        rule = self.create_rule(
            domicile_required=True,
            required_domicile='Punjab'
        )

        self.assertTrue(is_eligible(self.profile, rule))

    def test_domicile_requirement_fails(self):
        rule = self.create_rule(
            required_domicile='Sindh'
        )

        self.assertFalse(is_eligible(self.profile, rule))

    # -----------------------------------------
    # 6. MATRIC PERCENTAGE TESTS
    # -----------------------------------------

    def test_matric_percentage_requirement_passes(self):
        rule = self.create_rule(
            min_matric_percentage=80
        )

        self.assertTrue(is_eligible(self.profile, rule))

    def test_matric_percentage_requirement_fails(self):
        rule = self.create_rule(
            min_matric_percentage=85
        )

        self.assertFalse(is_eligible(self.profile, rule))

    # -----------------------------------------
    # 7. INTERMEDIATE PERCENTAGE TESTS
    # -----------------------------------------

    def test_intermediate_percentage_requirement_passes(self):
        rule = self.create_rule(
            min_intermediate_percentage=85
        )

        self.assertTrue(is_eligible(self.profile, rule))

    def test_intermediate_percentage_requirement_fails(self):
        rule = self.create_rule(
            min_intermediate_percentage=90
        )

        self.assertFalse(is_eligible(self.profile, rule))

    # -----------------------------------------
    # 8. CURRENT GPA TESTS
    # -----------------------------------------

    def test_current_gpa_requirement_passes(self):
        rule = self.create_rule(
            min_current_gpa=3.00,
            gpa_scale=4.00
        )

        self.assertTrue(is_eligible(self.profile, rule))

    def test_current_gpa_requirement_fails(self):
        rule = self.create_rule(
            min_current_gpa=3.80,
            gpa_scale=4.00
        )

        self.assertFalse(is_eligible(self.profile, rule))

    def test_gpa_scale_mismatch_fails(self):
        rule = self.create_rule(
            min_current_gpa=3.00,
            gpa_scale=5.00
        )

        self.assertFalse(is_eligible(self.profile, rule))

    # -----------------------------------------
    # 9. MISSING PROFILE INFORMATION
    # -----------------------------------------

    def test_missing_matric_marks_fails(self):
        self.profile.matric_obtained_marks = None
        self.profile.matric_total_marks = None
        self.profile.save()

        rule = self.create_rule(
            min_matric_percentage=70
        )

        self.assertFalse(is_eligible(self.profile, rule))

    def test_missing_intermediate_marks_fails(self):
        self.profile.intermediate_obtained_marks = None
        self.profile.intermediate_total_marks = None
        self.profile.save()

        rule = self.create_rule(
            min_intermediate_percentage=70
        )

        self.assertFalse(is_eligible(self.profile, rule))

    def test_missing_gpa_fails(self):
        self.profile.current_gpa = None
        self.profile.gpa_scale = None
        self.profile.save()

        rule = self.create_rule(
            min_current_gpa=2.50,
            gpa_scale=4.00
        )

        self.assertFalse(is_eligible(self.profile, rule))

    # -----------------------------------------
    # 10. NO CRITERIA TEST
    # -----------------------------------------

    def test_scheme_without_criteria_is_not_eligible(self):
        rule = self.create_rule()

        self.assertFalse(rule.has_criteria)
        self.assertFalse(is_eligible(self.profile, rule))

    # -----------------------------------------
    # 11. ALL CRITERIA TOGETHER
    # -----------------------------------------

    def test_all_criteria_must_pass(self):
        rule = self.create_rule(
            min_age=18,
            max_age=25,
            profession='Student',
            education_level='Bachelor',
            min_monthly_income=20000,
            max_monthly_income=40000,
            domicile_required=True,
            required_domicile='Punjab',
            min_matric_percentage=80,
            min_intermediate_percentage=85,
            min_current_gpa=3.00,
            gpa_scale=4.00
        )

        self.assertTrue(is_eligible(self.profile, rule))

    # -----------------------------------------
    # 12. SCHEME LEVEL ELIGIBILITY
    # -----------------------------------------

    def test_scheme_with_eligible_rule_passes(self):
        self.create_rule(
            profession='Student'
        )

        self.assertTrue(
            profile_qualifies_for_scheme(
                self.profile,
                self.scheme
            )
        )

    def test_scheme_without_rules_fails(self):
        self.assertFalse(
            profile_qualifies_for_scheme(
                self.profile,
                self.scheme
            )
        )

    def test_all_scheme_rules_must_pass(self):
        self.create_rule(
            profession='Student'
        )

        self.create_rule(
            profession='Farmer'
        )

        self.assertFalse(
            profile_qualifies_for_scheme(
                self.profile,
                self.scheme
            )
        )
