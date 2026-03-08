from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

from cards.models import Card
from spreads.models import Spread, SpreadPosition


class Reading(models.Model):
	CATEGORY_GENERAL = 'general'
	CATEGORY_LOVE = 'love'
	CATEGORY_WORK = 'work'
	CATEGORY_FINANCE = 'finance'
	QUESTION_CATEGORY_CHOICES = [
		(CATEGORY_GENERAL, _('General')),
		(CATEGORY_LOVE, _('Love')),
		(CATEGORY_WORK, _('Work')),
		(CATEGORY_FINANCE, _('Finance')),
	]
	SUBCATEGORY_GENERAL_CLARITY = 'general_clarity'
	SUBCATEGORY_GENERAL_DECISION = 'general_decision'
	SUBCATEGORY_GENERAL_TIMING = 'general_timing'
	SUBCATEGORY_LOVE_SINGLE = 'love_single'
	SUBCATEGORY_LOVE_TALKING = 'love_talking'
	SUBCATEGORY_LOVE_RELATIONSHIP = 'love_relationship'
	SUBCATEGORY_WORK_CHANGE = 'work_change'
	SUBCATEGORY_WORK_PROJECT = 'work_project'
	SUBCATEGORY_WORK_TEAM = 'work_team'
	SUBCATEGORY_FINANCE_INCOME = 'finance_income'
	SUBCATEGORY_FINANCE_SAVING = 'finance_saving'
	SUBCATEGORY_FINANCE_INVESTMENT = 'finance_investment'
	QUESTION_SUBCATEGORY_CHOICES = [
		(SUBCATEGORY_GENERAL_CLARITY, _('Clarity and direction')),
		(SUBCATEGORY_GENERAL_DECISION, _('Important decision')),
		(SUBCATEGORY_GENERAL_TIMING, _('Timing and next step')),
		(SUBCATEGORY_LOVE_SINGLE, _('Single / new connection')),
		(SUBCATEGORY_LOVE_TALKING, _('Talking stage / situationship')),
		(SUBCATEGORY_LOVE_RELATIONSHIP, _('Relationship / partner')),
		(SUBCATEGORY_WORK_CHANGE, _('Job change / career move')),
		(SUBCATEGORY_WORK_PROJECT, _('Current project / performance')),
		(SUBCATEGORY_WORK_TEAM, _('Team / manager / workplace dynamic')),
		(SUBCATEGORY_FINANCE_INCOME, _('Income / earning growth')),
		(SUBCATEGORY_FINANCE_SAVING, _('Saving / debt management')),
		(SUBCATEGORY_FINANCE_INVESTMENT, _('Investment / risk choice')),
	]
	CATEGORY_SUBCATEGORY_MAP = {
		CATEGORY_GENERAL: [
			SUBCATEGORY_GENERAL_CLARITY,
			SUBCATEGORY_GENERAL_DECISION,
			SUBCATEGORY_GENERAL_TIMING,
		],
		CATEGORY_LOVE: [
			SUBCATEGORY_LOVE_SINGLE,
			SUBCATEGORY_LOVE_TALKING,
			SUBCATEGORY_LOVE_RELATIONSHIP,
		],
		CATEGORY_WORK: [
			SUBCATEGORY_WORK_CHANGE,
			SUBCATEGORY_WORK_PROJECT,
			SUBCATEGORY_WORK_TEAM,
		],
		CATEGORY_FINANCE: [
			SUBCATEGORY_FINANCE_INCOME,
			SUBCATEGORY_FINANCE_SAVING,
			SUBCATEGORY_FINANCE_INVESTMENT,
		],
	}

	user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='readings')
	question = models.CharField(max_length=255)
	question_category = models.CharField(max_length=20, choices=QUESTION_CATEGORY_CHOICES, default=CATEGORY_GENERAL)
	question_subcategory = models.CharField(
		max_length=40,
		choices=QUESTION_SUBCATEGORY_CHOICES,
		default=SUBCATEGORY_GENERAL_CLARITY,
	)
	spread = models.ForeignKey(Spread, on_delete=models.PROTECT, related_name='readings')
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ['-created_at']

	def __str__(self):
		return f'Reading #{self.pk} - {self.user.username}'


class ReadingCard(models.Model):
	ORIENTATION_UPRIGHT = 'upright'
	ORIENTATION_REVERSED = 'reversed'
	ORIENTATION_CHOICES = [
		(ORIENTATION_UPRIGHT, _('Upright')),
		(ORIENTATION_REVERSED, _('Reversed')),
	]

	reading = models.ForeignKey(Reading, on_delete=models.CASCADE, related_name='reading_cards')
	card = models.ForeignKey(Card, on_delete=models.PROTECT, related_name='reading_cards')
	position = models.ForeignKey(SpreadPosition, on_delete=models.PROTECT)
	orientation = models.CharField(max_length=10, choices=ORIENTATION_CHOICES, default=ORIENTATION_UPRIGHT)
	uploaded_photo = models.ImageField(upload_to='reading_cards/', blank=True, null=True)

	class Meta:
		ordering = ['position__position_number']
		unique_together = ('reading', 'position')

	def __str__(self):
		return f'{self.reading} - {self.position.position_name}: {self.card.name}'
