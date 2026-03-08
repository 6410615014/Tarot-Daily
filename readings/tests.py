from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from accounts.models import UserProfile
from cards.models import Card
from spreads.models import Spread, SpreadPosition

from .models import Reading, ReadingCard
from .views import build_summary


class ReadingFlowTests(TestCase):
	@classmethod
	def setUpTestData(cls):
		cls.user = User.objects.create_user(username='reader', password='Pass12345!')
		UserProfile.objects.create(user=cls.user, usage_mode=UserProfile.MODE_TRAINING)
		cls.spread = Spread.objects.create(name='3 Card', description='Past present future', number_of_cards=3)
		cls.position_1 = SpreadPosition.objects.create(spread=cls.spread, position_number=1, position_name='Past')
		cls.position_2 = SpreadPosition.objects.create(spread=cls.spread, position_number=2, position_name='Present')
		cls.position_3 = SpreadPosition.objects.create(spread=cls.spread, position_number=3, position_name='Future')

		cls.card_1 = Card.objects.create(
			name='The Fool',
			arcana_type=Card.ARCANA_MAJOR,
			suit='',
			number=0,
			keywords='new start, innocence',
			keywords_th='เริ่มต้นใหม่, ไร้เดียงสา',
			meaning_upright='A fresh beginning.',
			meaning_upright_th='การเริ่มต้นใหม่',
			meaning_reversed='Naive action.',
			meaning_reversed_th='การตัดสินใจที่หุนหัน',
			image_url='https://example.com/fool.jpg',
		)
		cls.card_2 = Card.objects.create(
			name='Ace of Cups',
			arcana_type=Card.ARCANA_MINOR,
			suit=Card.SUIT_CUPS,
			number=1,
			keywords='emotion, compassion',
			keywords_th='อารมณ์, ความเมตตา',
			meaning_upright='Heart opening.',
			meaning_upright_th='เปิดใจรับความรู้สึก',
			meaning_reversed='Blocked feelings.',
			meaning_reversed_th='อารมณ์ติดขัด',
			image_url='https://example.com/cups.jpg',
		)
		cls.card_3 = Card.objects.create(
			name='Two of Swords',
			arcana_type=Card.ARCANA_MINOR,
			suit=Card.SUIT_SWORDS,
			number=2,
			keywords='decision, tension',
			keywords_th='การตัดสินใจ, ความตึงเครียด',
			meaning_upright='Need clear choice.',
			meaning_upright_th='ต้องตัดสินใจให้ชัด',
			meaning_reversed='Avoiding truth.',
			meaning_reversed_th='หลีกเลี่ยงความจริง',
			image_url='https://example.com/swords.jpg',
		)
		cls.extra_card = Card.objects.create(
			name='Three of Wands',
			arcana_type=Card.ARCANA_MINOR,
			suit=Card.SUIT_WANDS,
			number=3,
			keywords='expansion, planning',
			meaning_upright='Progress through vision.',
			meaning_reversed='Delay in progress.',
			image_url='https://example.com/wands.jpg',
		)

	def setUp(self):
		self.client.login(username='reader', password='Pass12345!')

	def test_general_mode_cannot_open_training_quiz(self):
		UserProfile.objects.filter(user=self.user).update(usage_mode=UserProfile.MODE_GENERAL)
		response = self.client.get(reverse('quiz_mode'))
		self.assertEqual(response.status_code, 302)
		self.assertRedirects(response, reverse('home'))

	def test_card_input_requires_all_positions(self):
		response = self.client.post(
			reverse('card_input', args=[self.spread.id]),
			{
				'question': 'Will this week go well?',
				'question_category': Reading.CATEGORY_GENERAL,
				'question_subcategory': Reading.SUBCATEGORY_GENERAL_CLARITY,
				f'card_{self.position_1.id}': self.card_1.id,
				f'orientation_{self.position_1.id}': ReadingCard.ORIENTATION_UPRIGHT,
				f'orientation_{self.position_2.id}': ReadingCard.ORIENTATION_UPRIGHT,
				f'orientation_{self.position_3.id}': ReadingCard.ORIENTATION_UPRIGHT,
			},
		)

		self.assertEqual(response.status_code, 200)
		self.assertEqual(Reading.objects.count(), 0)

	def test_card_input_creates_reading_when_complete(self):
		response = self.client.post(
			reverse('card_input', args=[self.spread.id]),
			{
				'question': 'What should I focus on?',
				'question_category': Reading.CATEGORY_WORK,
				'question_subcategory': Reading.SUBCATEGORY_WORK_PROJECT,
				f'card_{self.position_1.id}': self.card_1.id,
				f'orientation_{self.position_1.id}': ReadingCard.ORIENTATION_UPRIGHT,
				f'card_{self.position_2.id}': self.card_2.id,
				f'orientation_{self.position_2.id}': ReadingCard.ORIENTATION_REVERSED,
				f'card_{self.position_3.id}': self.card_3.id,
				f'orientation_{self.position_3.id}': ReadingCard.ORIENTATION_UPRIGHT,
			},
		)

		reading = Reading.objects.first()
		self.assertIsNotNone(reading)
		self.assertRedirects(response, reverse('training_mode', args=[reading.id]))
		self.assertEqual(reading.reading_cards.count(), 3)

	def test_build_summary_returns_actionable_text(self):
		reading = Reading.objects.create(
			user=self.user,
			question='Career next move?',
			question_category=Reading.CATEGORY_WORK,
			question_subcategory=Reading.SUBCATEGORY_WORK_CHANGE,
			spread=self.spread,
		)
		ReadingCard.objects.create(reading=reading, card=self.card_1, position=self.position_1, orientation='upright')
		ReadingCard.objects.create(reading=reading, card=self.card_2, position=self.position_2, orientation='upright')
		ReadingCard.objects.create(reading=reading, card=self.card_3, position=self.position_3, orientation='reversed')

		text = build_summary(reading, list(reading.reading_cards.select_related('card', 'position').all()))

		self.assertIn('Action plan', text)
		self.assertIn('Question category', text)

	def test_quiz_mode_progresses_with_valid_submission(self):
		response = self.client.get(reverse('quiz_mode'))
		self.assertEqual(response.status_code, 200)
		self.assertIn('question_card', response.context)
		self.assertTrue(response.context['options'])

		session = self.client.session
		state = session.get('tarot_quiz_state', {})
		current_card = Card.objects.get(pk=state['current_card_id'])
		options = state['options']
		correct = current_card.keywords.split(',')[0].strip()

		response_post = self.client.post(reverse('quiz_mode'), {'answer': correct})
		self.assertEqual(response_post.status_code, 302)

		state_after = self.client.session.get('tarot_quiz_state', {})
		self.assertEqual(state_after.get('total'), 1)
		self.assertEqual(state_after.get('score'), 1)

	def test_quiz_tracks_mistakes_and_starts_mistake_practice(self):
		self.client.get(reverse('quiz_mode'))
		state = self.client.session.get('tarot_quiz_state', {})
		current_card = Card.objects.get(pk=state['current_card_id'])
		correct = current_card.keywords.split(',')[0].strip()
		wrong_option = next(opt for opt in state['options'] if opt != correct)

		self.client.post(reverse('quiz_mode'), {'answer': wrong_option})
		state_after_wrong = self.client.session.get('tarot_quiz_state', {})

		card_stats = state_after_wrong.get('mistake_stats', {}).get(str(current_card.id), {})
		self.assertEqual(card_stats.get('wrong'), 1)
		self.assertGreaterEqual(len(state_after_wrong.get('review_queue', [])), 1)

		response = self.client.get(f"{reverse('quiz_mode')}?practice=mistakes")
		self.assertEqual(response.status_code, 302)

		state_mistake_mode = self.client.session.get('tarot_quiz_state', {})
		self.assertEqual(state_mistake_mode.get('mode'), 'mistakes')
		self.assertGreater(state_mistake_mode.get('review_generated', 0), 0)
