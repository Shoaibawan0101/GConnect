
from datetime import date, timedelta
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

from apps.profiles.models import Profile
from apps.profiles.forms import ProfileForm
from apps.provinces.models import Province


User = get_user_model()


class ProfileModelTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            cnic='1234567890123',
            email='profiletest@gconnect.local',
            full_name='Profile Test User',
            contact_number='03001234567',
            password='TestPassword#2026'
        )

        self.province = Province.objects.create(
            name='Test Province',
            code='TST',
            is_federal=False
        )

    def test_profile_creation(self):
        profile = Profile.objects.create(
            user=self.user,
            province=self.province,
            district='Test District',
            domicile='Test Domicile',
            education='Bachelor',
            monthly_income=Decimal('50000.00'),
            date_of_birth=date(2000, 1, 1)
        )

        self.assertEqual(profile.user, self.user)
        self.assertEqual(profile.province, self.province)

    def test_age_calculation(self):
        profile = Profile.objects.create(
            user=self.user,
            date_of_birth=date(2000, 1, 1)
        )

        today = date.today()
        expected_age = today.year - 2000 - (
            (today.month, today.day) < (1, 1)
        )

        self.assertEqual(profile.age, expected_age)

    def test_missing_date_of_birth(self):
        profile = Profile.objects.create(user=self.user)
        self.assertIsNone(profile.age)

    def test_empty_profile_completion(self):
        profile = Profile.objects.create(user=self.user)
        self.assertEqual(profile.completion_percentage, 0)

    def test_complete_profile_percentage(self):
        profile = Profile.objects.create(
            user=self.user,
            province=self.province,
            district='Test District',
            domicile='Test Domicile',
            date_of_birth=date(2000, 1, 1),
            education='Bachelor',
            monthly_income=Decimal('50000.00'),
            profession='Employed',
            education_status='Educated'
        )

        self.assertEqual(profile.completion_percentage, 100)


class ProfileFormTests(TestCase):

    def setUp(self):
        self.province = Province.objects.create(
            name='Form Test Province',
            code='FTP',
            is_federal=False
        )

    def test_valid_profile_form(self):
        form = ProfileForm(data={
            'province': self.province.pk,
            'district': 'Mianwali',
            'domicile': 'Mianwali',
            'date_of_birth': '2000-01-01',
            'education': 'Bachelor',
            'monthly_income': '50000',
            'profession': 'Employed',
            'education_status': 'Educated',
        })

        self.assertTrue(form.is_valid(), form.errors)

    def test_future_date_rejected(self):
        future_date = date.today() + timedelta(days=1)

        form = ProfileForm(data={
            'date_of_birth': future_date.isoformat()
        })

        self.assertFalse(form.is_valid())
        self.assertIn('date_of_birth', form.errors)

    def test_negative_income_rejected(self):
        form = ProfileForm(data={
            'monthly_income': '-500'
        })

        self.assertFalse(form.is_valid())
        self.assertIn('monthly_income', form.errors)


class ProfileViewTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            cnic='9876543210123',
            email='viewtest@gconnect.local',
            full_name='View Test User',
            contact_number='03001112222',
            password='TestPassword#2026'
        )

    def test_profile_requires_login(self):
        response = self.client.get(reverse('profile'))

        self.assertRedirects(
            response,
            '/accounts/login/?next=/profile/'
        )

    def test_profile_page_loads(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse('profile'))

        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            Profile.objects.filter(user=self.user).exists()
        )

    def test_profile_update(self):
        self.client.force_login(self.user)

        province = Province.objects.create(
            name='View Test Province',
            code='VTP',
            is_federal=False
        )

        response = self.client.post(
            reverse('profile'),
            {
                'province': province.pk,
                'district': 'Mianwali',
                'domicile': 'Mianwali',
                'date_of_birth': '2000-01-01',
                'education': 'Bachelor',
                'monthly_income': '50000',
                'profession': 'Employed',
                'education_status': 'Educated',
            }
        )

        self.assertRedirects(response, reverse('profile'))

        profile = Profile.objects.get(user=self.user)

        self.assertEqual(profile.district, 'Mianwali')
        self.assertEqual(profile.education, 'Bachelor')
        self.assertEqual(
            profile.monthly_income,
            Decimal('50000')
        )
