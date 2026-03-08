import logging

from django.contrib.auth import views as auth_views
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils.translation import gettext as _

from .forms import UserLoginForm, UserProfileForm, UserRegisterForm
from .models import UserProfile
from tarot_training.rate_limit import is_limited, rate_limit_post


logger = logging.getLogger(__name__)


class ThrottledLoginView(auth_views.LoginView):
	template_name = 'registration/login.html'
	authentication_form = UserLoginForm

	def post(self, request, *args, **kwargs):
		if is_limited(request, 'login', limit=15, window=60):
			messages.error(request, _('Too many login attempts. Please wait a minute and try again.'))
			logger.warning('Login rate limit triggered for IP')
			return redirect('login')
		return super().post(request, *args, **kwargs)


@rate_limit_post('register', limit=10, window=60)
def register_view(request):
	if request.user.is_authenticated:
		return redirect('home')

	if request.method == 'POST':
		form = UserRegisterForm(request.POST)
		if form.is_valid():
			form.save()
			messages.success(request, _('Account created successfully. Please log in.'))
			return redirect('login')
	else:
		form = UserRegisterForm()

	return render(request, 'registration/register.html', {'form': form})


@login_required
def profile_view(request):
	profile, _created = UserProfile.objects.get_or_create(user=request.user)

	if request.method == 'POST':
		form = UserProfileForm(request.POST, request.FILES, instance=request.user)
		if form.is_valid():
			form.save()
			messages.success(request, _('Profile updated successfully.'))
			return redirect('profile')
	else:
		form = UserProfileForm(instance=request.user)

	return render(request, 'accounts/profile.html', {'form': form, 'profile': profile})
