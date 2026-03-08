from .models import UserProfile


def profile_nav_context(request):
    if not getattr(request, 'user', None) or not request.user.is_authenticated:
        return {
            'nav_avatar_url': '',
            'nav_avatar_initial': '',
            'user_usage_mode': '',
            'user_usage_label': '',
            'is_training_user': False,
        }

    profile = UserProfile.objects.filter(user=request.user).only('avatar', 'usage_mode').first()
    avatar_url = ''
    usage_mode = UserProfile.MODE_GENERAL
    if profile and profile.avatar:
        avatar_url = profile.avatar.url
    if profile and profile.usage_mode:
        usage_mode = profile.usage_mode

    initial = (request.user.username[:1] or '?').upper()
    return {
        'nav_avatar_url': avatar_url,
        'nav_avatar_initial': initial,
        'user_usage_mode': usage_mode,
        'user_usage_label': profile.get_usage_mode_display() if profile else '',
        'is_training_user': usage_mode == UserProfile.MODE_TRAINING,
    }
