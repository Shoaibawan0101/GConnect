
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile

from apps.documents.models import Document
from apps.schemes.models import Scheme
from apps.provinces.models import Province
from apps.categories.models import Category
from apps.profiles.models import Profile
from apps.eligibility.models import Eligibility


User = get_user_model()


class DocumentModelTests(TestCase):

    def setUp(self):
        self.federal = Province.objects.create(
            name='Federal',
            code='FED',
            is_federal=True
        )

        self.category = Category.objects.create(
            name='Scholarships'
        )

        self.scheme = Scheme.objects.create(
            title='Test Scholarship',
            description='Test scholarship description',
            province=self.federal,
            category=self.category
        )

    def test_document_creation(self):
        document = Document.objects.create(
            scheme=self.scheme,
            name='CNIC',
            description='Copy of CNIC',
            is_mandatory=True
        )

        self.assertEqual(Document.objects.count(), 1)
        self.assertEqual(document.name, 'CNIC')
        self.assertTrue(document.is_mandatory)

    def test_optional_document_creation(self):
        document = Document.objects.create(
            scheme=self.scheme,
            name='Passport Size Photograph',
            is_mandatory=False
        )

        self.assertFalse(document.is_mandatory)

    def test_pdf_attachment(self):
        uploaded_file = SimpleUploadedFile(
            'application_form.pdf',
            b'%PDF-1.4 test content',
            content_type='application/pdf'
        )

        document = Document.objects.create(
            scheme=self.scheme,
            name='Application Form',
            attachment=uploaded_file
        )

        self.assertTrue(document.attachment.name.endswith('.pdf'))

        document.attachment.delete(save=False)


class SchemeDocumentDetailTests(TestCase):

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

        self.category = Category.objects.create(
            name='Scholarships'
        )

        self.user = User.objects.create_user(
            cnic='1234567890123',
            email='documents@example.com',
            full_name='Document Test User',
            contact_number='03001234567',
            password='TestPass123!'
        )

        # Complete student profile
        Profile.objects.create(
            user=self.user,
            province=self.punjab,
            district='Lahore',
            domicile='Punjab',
            date_of_birth='2003-05-15',
            monthly_income=0,
            profession='Student',
            education='Bachelor',
            institution_name='Test University',
            program_name='BS Computer Science',
            current_year_semester='5th Semester'
        )

        # Federal scheme
        self.federal_scheme = Scheme.objects.create(
            title='Federal Scholarship',
            description='Federal scholarship',
            province=self.federal,
            category=self.category
        )

        # Punjab scheme
        self.punjab_scheme = Scheme.objects.create(
            title='Punjab Scholarship',
            description='Punjab scholarship',
            province=self.punjab,
            category=self.category
        )

        # Sindh scheme
        self.sindh_scheme = Scheme.objects.create(
            title='Sindh Scholarship',
            description='Sindh scholarship',
            province=self.sindh,
            category=self.category
        )

        # Eligibility criteria for Federal scheme
        Eligibility.objects.create(
            scheme=self.federal_scheme,
            profession='Student'
        )

        # Eligibility criteria for Punjab scheme
        Eligibility.objects.create(
            scheme=self.punjab_scheme,
            profession='Student'
        )

        # Eligibility criteria for Sindh scheme
        Eligibility.objects.create(
            scheme=self.sindh_scheme,
            profession='Student'
        )

        Document.objects.create(
            scheme=self.punjab_scheme,
            name='Domicile Certificate',
            description='Required domicile document',
            is_mandatory=True
        )

    def test_login_required(self):
        response = self.client.get(
            reverse(
                'scheme_detail',
                args=[self.punjab_scheme.id]
            )
        )

        self.assertEqual(response.status_code, 302)

    def test_scheme_details_and_documents_display(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse(
                'scheme_detail',
                args=[self.punjab_scheme.id]
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Punjab Scholarship')
        self.assertContains(response, 'Domicile Certificate')

    def test_user_cannot_access_other_province_scheme(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse(
                'scheme_detail',
                args=[self.sindh_scheme.id]
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_federal_scheme_is_accessible(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse(
                'scheme_detail',
                args=[self.federal_scheme.id]
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_incomplete_profile_cannot_access_scheme_detail(self):
        incomplete_user = User.objects.create_user(
            cnic='1234567890124',
            email='incomplete@example.com',
            full_name='Incomplete User',
            contact_number='03001234568',
            password='TestPass123!'
        )

        Profile.objects.create(
            user=incomplete_user,
            province=self.punjab
        )

        self.client.force_login(incomplete_user)

        response = self.client.get(
            reverse(
                'scheme_detail',
                args=[self.punjab_scheme.id]
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            'schemes/profile_incomplete.html'
        )
        self.assertContains(response, 'Complete Your Profile First')

    def test_user_without_profile_cannot_access_scheme_detail(self):
        new_user = User.objects.create_user(
            cnic='1234567890125',
            email='noprofile@example.com',
            full_name='No Profile User',
            contact_number='03001234569',
            password='TestPass123!'
        )

        self.client.force_login(new_user)

        response = self.client.get(
            reverse(
                'scheme_detail',
                args=[self.punjab_scheme.id]
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            'schemes/profile_incomplete.html'
        )
