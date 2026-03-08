from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.utils.translation import gettext_lazy as _

from .models import UserProfile


class UserLoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update(
            {
                'class': 'form-control',
                'placeholder': _('Username'),
                'autofocus': True,
            }
        )
        self.fields['password'].widget.attrs.update(
            {
                'class': 'form-control',
                'placeholder': _('Password'),
            }
        )


class UserRegisterForm(UserCreationForm):
    email = forms.EmailField(required=False)
    usage_mode = forms.ChoiceField(
        choices=UserProfile.MODE_CHOICES,
        initial=UserProfile.MODE_GENERAL,
        label=_('Use mode'),
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'usage_mode', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            css = 'form-select' if name == 'usage_mode' else 'form-control'
            field.widget.attrs.update({'class': css})

        self.fields['username'].widget.attrs.update({'placeholder': _('Choose a username')})
        self.fields['email'].widget.attrs.update({'placeholder': _('Email (optional)')})
        self.fields['password1'].widget.attrs.update({'placeholder': _('Create password')})
        self.fields['password2'].widget.attrs.update({'placeholder': _('Confirm password')})

        # Keep registration page cleaner; password policy can still be enforced server-side.
        self.fields['password1'].help_text = ''
        self.fields['password2'].help_text = ''

    def save(self, commit=True):
        user = super().save(commit=commit)
        usage_mode = self.cleaned_data.get('usage_mode', UserProfile.MODE_GENERAL)
        if commit:
            profile, _ = UserProfile.objects.get_or_create(user=user)
            profile.usage_mode = usage_mode
            profile.save(update_fields=['usage_mode'])
        return user


class UserProfileForm(forms.ModelForm):
    avatar = forms.ImageField(required=False, label=_('Profile image'))
    usage_mode = forms.ChoiceField(
        choices=UserProfile.MODE_CHOICES,
        label=_('Use mode'),
    )

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email')
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        profile = getattr(self.instance, 'profile', None)
        if profile and profile.avatar:
            self.fields['avatar'].initial = profile.avatar
        self.fields['avatar'].widget.attrs.update({'class': 'form-control'})
        self.fields['usage_mode'].widget.attrs.update({'class': 'form-select'})
        self.fields['usage_mode'].initial = profile.usage_mode if profile else UserProfile.MODE_GENERAL

    def clean_email(self):
        email = (self.cleaned_data.get('email') or '').strip()
        if not email:
            return email

        duplicate = User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk)
        if duplicate.exists():
            raise forms.ValidationError(_('This email is already used by another account.'))
        return email

    def save(self, commit=True):
        user = super().save(commit=commit)
        profile, _created = UserProfile.objects.get_or_create(user=user)
        avatar = self.cleaned_data.get('avatar')
        profile.usage_mode = self.cleaned_data.get('usage_mode', UserProfile.MODE_GENERAL)
        if avatar is not None:
            profile.avatar = avatar
        profile.save()
        return user