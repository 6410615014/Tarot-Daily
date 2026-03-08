from functools import wraps

from django.contrib import messages
from django.shortcuts import redirect
from django.utils.translation import gettext as _

from .models import UserProfile


def require_training_mode(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        profile, _created = UserProfile.objects.get_or_create(user=request.user)
        if profile.usage_mode != UserProfile.MODE_TRAINING:
            messages.info(
                request,
                _('This feature is for Training Mode. Switch your account mode in Profile to use it.'),
            )
            return redirect('home')
        return view_func(request, *args, **kwargs)

    return wrapper
