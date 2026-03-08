from django.db import models


class Spread(models.Model):
	name = models.CharField(max_length=100, unique=True)
	description = models.TextField()
	number_of_cards = models.PositiveSmallIntegerField()

	class Meta:
		ordering = ['number_of_cards']

	def __str__(self):
		return f'{self.name} ({self.number_of_cards} cards)'


class SpreadPosition(models.Model):
	spread = models.ForeignKey(Spread, on_delete=models.CASCADE, related_name='positions')
	position_number = models.PositiveSmallIntegerField()
	position_name = models.CharField(max_length=80)
	description = models.TextField(blank=True)

	class Meta:
		ordering = ['position_number']
		unique_together = ('spread', 'position_number')

	def __str__(self):
		return f'{self.spread.name} - {self.position_number}: {self.position_name}'
