from django.db import models
from django.utils.translation import gettext_lazy as _


class Card(models.Model):
	ARCANA_MAJOR = 'major'
	ARCANA_MINOR = 'minor'
	ARCANA_CHOICES = [
		(ARCANA_MAJOR, _('Major Arcana')),
		(ARCANA_MINOR, _('Minor Arcana')),
	]

	SUIT_CUPS = 'cups'
	SUIT_PENTACLES = 'pentacles'
	SUIT_SWORDS = 'swords'
	SUIT_WANDS = 'wands'
	SUIT_CHOICES = [
		('', _('No Suit')),
		(SUIT_CUPS, _('Cups')),
		(SUIT_PENTACLES, _('Pentacles')),
		(SUIT_SWORDS, _('Swords')),
		(SUIT_WANDS, _('Wands')),
	]

	name = models.CharField(max_length=120, unique=True)
	thai_pronunciation = models.CharField(max_length=160, blank=True)
	arcana_type = models.CharField(max_length=10, choices=ARCANA_CHOICES)
	suit = models.CharField(max_length=20, choices=SUIT_CHOICES, blank=True)
	number = models.PositiveSmallIntegerField()
	keywords = models.CharField(max_length=255, help_text=_('Comma-separated keywords'))
	keywords_th = models.CharField(max_length=255, blank=True, help_text=_('Comma-separated Thai keywords'))
	meaning_upright = models.TextField()
	meaning_upright_th = models.TextField(blank=True)
	meaning_reversed = models.TextField()
	meaning_reversed_th = models.TextField(blank=True)
	image = models.ImageField(upload_to='cards/', blank=True, null=True)
	image_url = models.URLField(blank=True)

	class Meta:
		ordering = ['arcana_type', 'suit', 'number']

	def __str__(self):
		return self.name

	@property
	def display_image_url(self):
		if self.image:
			return self.image.url
		return self.image_url
