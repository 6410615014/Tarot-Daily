from functools import wraps
from time import time

from django.core.cache import cache


def _client_ip(request):
    xff = request.META.get('HTTP_X_FORWARDED_FOR', '')
    if xff:
        return xff.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', 'unknown')


def is_limited(request, key_prefix, limit=12, window=60):
    bucket = int(time() // window)
    key = f"rl:{key_prefix}:{_client_ip(request)}:{bucket}"
    count = cache.get(key, 0)
    if count >= limit:
        return True
    cache.set(key, count + 1, timeout=window)
    return False


def rate_limit_post(key_prefix, limit=12, window=60):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if request.method == 'POST' and is_limited(request, key_prefix, limit, window):
                from django.contrib import messages
                from django.shortcuts import redirect
                from django.utils.translation import gettext as _

                messages.error(request, _('Too many requests. Please wait a minute and try again.'))
                return redirect(request.path)
            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator
