
from django.test import TestCase, Client
from django.core.exceptions import ValidationError
from django.urls import reverse
from django.contrib.auth import get_user_model

from apps.schemes.models import Scheme
from apps.provinces.models import Province
from apps.categories.models import Category
from apps.profiles.models import Profile


User = get_user_model()


class SchemeModelTests(TestCase):

    def setUp(self):
        self.federal = Province.objects.create(
            name='Federal',
            code='FED',
            is_federal=True
        )

        self.punjab = Province.objects.create(
            name='Punjab',
            code='PUN',
            is_federal=False
        )

        self.category = Category.objects.create(
            name='Scholarships'
        )

    def create_scheme(self, title='Test Scholarship', **kwargs):
        scheme = Scheme(
            title=title,
            description='Test scheme description',
            province=kwargs.get('province', self.federal),
            category=kwargs.get('category', self.category),
            start_date=kwargs.get('start_date'),
            deadline=kwargs.get('deadline'),
        )
        return scheme

    def test_scheme_creation(self):
        scheme = self.create_scheme()
        scheme.full_clean()
        scheme.save()

        self.assertEqual(Scheme.objects.count(), 1)
        self.assertEqual(scheme.title, 'Test Scholarship')

    def test_deadline_before_start_date_is_invalid(self):
        scheme = self.create_scheme(
            start_date='2027-02-01',
            deadline='2027-01-01'
        )

        with self.assertRaises(ValidationError):
            scheme.full_clean()


class SchemeListTests(TestCase):

    def setUp(self):
        self.client = Client()

        self.federal = Province.objects.create(
            name='Federal',
            code='FED',
            is_federal=True
        )

        self.punjab = Province.objects.create(
            name='Punjab',
            code='PUN'
        )

        self.sindh = Province.objects.create(
            name='Sindh',
            code='SIN'
        )

        self.scholarship = Category.objects.create(
            name='Scholarships'
        )

        self.financial = Category.objects.create(
            name='Financial Assistance'
        )

        self.user = User.objects.create_user(
            cnic='1234567890123',
            email='test@example.com',
            full_name='Test User',
            contact_number='03001234567',
            password='TestPass123!'
        )

        Profile.objects.create(
            user=self.user,
            province=self.punjab
        )

        Scheme.objects.create(
            title='Federal Scholarship',
            description='Federal student scholarship',
            province=self.federal,
            category=self.scholarship,
            is_active=True
        )

        Scheme.objects.create(
            title='Punjab Scholarship',
            description='Punjab student scholarship',
            province=self.punjab,
            category=self.scholarship,
            is_active=True
        )

        Scheme.objects.create(
            title='Sindh Scholarship',
            description='Sindh student scholarship',
            province=self.sindh,
            category=self.scholarship,
            is_active=True
        )

        Scheme.objects.create(
            title='Punjab Financial Support',
            description='Financial support for students',
            province=self.punjab,
            category=self.financial,
            is_active=True
        )

    def test_login_required(self):
        response = self.client.get(reverse('scheme_list'))

        self.assertEqual(response.status_code, 302)

    def test_federal_and_user_province_schemes_visible(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse('scheme_list'))

        self.assertContains(response, 'Federal Scholarship')
        self.assertContains(response, 'Punjab Scholarship')
        self.assertNotContains(response, 'Sindh Scholarship')

    def test_category_filter(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse('scheme_list'),
            {'category': self.financial.id}
        )

        self.assertContains(response, 'Punjab Financial Support')
        self.assertNotContains(response, 'Punjab Scholarship')

    def test_keyword_search(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse('scheme_list'),
            {'q': 'Financial Support'}
        )

        self.assertContains(response, 'Punjab Financial Support')
        self.assertNotContains(response, 'Punjab Scholarship')
