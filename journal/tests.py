from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import UserProfile
from cards.models import Card
from readings.models import Reading, ReadingCard
from spreads.models import Spread, SpreadPosition

from .models import JournalEntry


class JournalInsightsTests(TestCase):
	@classmethod
	def setUpTestData(cls):
		cls.user = User.objects.create_user(username='journaler', password='Pass12345!')
		UserProfile.objects.create(user=cls.user, usage_mode=UserProfile.MODE_TRAINING)
		cls.spread = Spread.objects.create(name='Daily', description='Quick insight', number_of_cards=1)
		cls.position = SpreadPosition.objects.create(spread=cls.spread, position_number=1, position_name='Focus')
		cls.card = Card.objects.create(
			name='The Magician',
			arcana_type=Card.ARCANA_MAJOR,
			suit='',
			number=1,
			keywords='skill, intention',
			meaning_upright='Focused action.',
			meaning_reversed='Scattered energy.',
			image_url='https://example.com/magician.jpg',
		)

	def setUp(self):
		self.client.login(username='journaler', password='Pass12345!')

	def test_general_mode_cannot_open_journal_analytics(self):
		UserProfile.objects.filter(user=self.user).update(usage_mode=UserProfile.MODE_GENERAL)
		response = self.client.get(reverse('journal_analytics'))
		self.assertEqual(response.status_code, 302)
		self.assertRedirects(response, reverse('home'))

	def _create_entry(self, days_ago=0, category=Reading.CATEGORY_GENERAL, subcategory=Reading.SUBCATEGORY_GENERAL_CLARITY):
		reading = Reading.objects.create(
			user=self.user,
			question='Test question',
			question_category=category,
			question_subcategory=subcategory,
			spread=self.spread,
		)
		ReadingCard.objects.create(
			reading=reading,
			card=self.card,
			position=self.position,
			orientation=ReadingCard.ORIENTATION_UPRIGHT,
		)
		entry = JournalEntry.objects.create(user=self.user, reading=reading, user_interpretation='My note', reflection='My reflection')
		if days_ago:
			when = timezone.now() - timedelta(days=days_ago)
			JournalEntry.objects.filter(pk=entry.pk).update(created_at=when)
		return entry

	def test_analytics_page_contains_new_insights_context(self):
		self._create_entry(days_ago=0, category=Reading.CATEGORY_LOVE, subcategory=Reading.SUBCATEGORY_LOVE_SINGLE)
		self._create_entry(days_ago=2, category=Reading.CATEGORY_WORK, subcategory=Reading.SUBCATEGORY_WORK_PROJECT)

		response = self.client.get(reverse('journal_analytics'))

		self.assertEqual(response.status_code, 200)
		self.assertIn('last_14_days', response.context)
		self.assertEqual(len(response.context['last_14_days']), 14)
		self.assertIn('current_streak', response.context)
		self.assertIn('insight', response.context)
		self.assertGreaterEqual(response.context['entries_last_7_days'], 1)

	def test_analytics_uses_human_labels_for_categories(self):
		self._create_entry(category=Reading.CATEGORY_FINANCE, subcategory=Reading.SUBCATEGORY_FINANCE_SAVING)

		response = self.client.get(reverse('journal_analytics'))
		category_rows = response.context['category_counts']
		subcategory_rows = response.context['subcategory_counts']

		self.assertTrue(any('Finance' in row['label'] for row in category_rows))
		self.assertTrue(any('Saving' in row['label'] for row in subcategory_rows))
