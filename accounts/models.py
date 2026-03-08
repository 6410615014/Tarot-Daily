from django.db import models
from django.contrib.auth.models import User
from django.utils.translation import gettext_lazy as _


class UserProfile(models.Model):
	MODE_GENERAL = 'general'
	MODE_TRAINING = 'training'
	MODE_CHOICES = [
		(MODE_GENERAL, _('General User')),
		(MODE_TRAINING, _('Training User')),
	]

	user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
	avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
	usage_mode = models.CharField(max_length=20, choices=MODE_CHOICES, default=MODE_GENERAL)

	def __str__(self):
		return f'Profile: {self.user.username}'
