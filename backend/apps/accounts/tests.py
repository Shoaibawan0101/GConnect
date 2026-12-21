
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model


User = get_user_model()


class AuthenticationTests(TestCase):

    def test_authentication_flow(self):

        # 1. Register a test user
        registration_data = {
            'cnic': '1234567890123',
            'email': 'test@gconnect.local',
            'full_name': 'Test User',
            'contact_number': '03001234567',
            'password1': 'GConnectTest#2026',
            'password2': 'GConnectTest#2026',
        }

        response = self.client.post(
            reverse('register'),
            registration_data
        )

        self.assertRedirects(response, reverse('login'))

        # 2. Verify account creation and password hashing
        user = User.objects.get(cnic='1234567890123')

        self.assertTrue(
            user.check_password('GConnectTest#2026')
        )
        # Simulate successful email verification
        user.email_verified = True
        user.is_active = True
        user.save(update_fields=['email_verified', 'is_active'])

        # 3. Login using CNIC and password
        response = self.client.post(
            reverse('login'),
            {
                'cnic': '1234567890123',
                'password': 'GConnectTest#2026',
            }
        )

        self.assertRedirects(response, reverse('home'))

        # 4. Verify access to authenticated dashboard
        response = self.client.get(reverse('home'))

        self.assertEqual(response.status_code, 200)

        # 5. Logout
        response = self.client.post(reverse('logout'))

        self.assertRedirects(response, reverse('home'))

        # 6. Verify public landing page loads after logout
        response = self.client.get(reverse('home'))

        self.assertEqual(response.status_code, 200)

    def test_authentication_pages_load(self):

        response = self.client.get(reverse('register'))
        self.assertEqual(response.status_code, 200)

        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
