from django.conf import settings
from django.db import models

from readings.models import Reading


class JournalEntry(models.Model):
	user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='journal_entries')
	reading = models.OneToOneField(Reading, on_delete=models.CASCADE, related_name='journal_entry')
	user_interpretation = models.TextField()
	reflection = models.TextField(blank=True)
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ['-created_at']

	def __str__(self):
		return f'Journal Entry #{self.pk} by {self.user.username}'
