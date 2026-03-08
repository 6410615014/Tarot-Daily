from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class AccountFlowTests(TestCase):
	def test_register_creates_user_and_redirects_to_login(self):
		response = self.client.post(
			reverse('register'),
			{
				'username': 'newuser',
				'email': 'new@example.com',
				'usage_mode': 'general',
				'password1': 'StrongPass123!',
				'password2': 'StrongPass123!',
			},
		)

		self.assertRedirects(response, reverse('login'))
		self.assertTrue(User.objects.filter(username='newuser').exists())

	def test_throttled_login_redirects_when_rate_limited(self):
		user = User.objects.create_user(username='reader', password='Pass12345!')

		with patch('accounts.views.is_limited', return_value=True):
			response = self.client.post(
				reverse('login'),
				{
					'username': user.username,
					'password': 'Pass12345!',
				},
			)

		self.assertRedirects(response, reverse('login'))

	def test_profile_requires_authentication(self):
		response = self.client.get(reverse('profile'))
		self.assertEqual(response.status_code, 302)
		self.assertIn(reverse('login'), response.url)
