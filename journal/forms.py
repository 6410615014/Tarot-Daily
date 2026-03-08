from django import forms

from .models import JournalEntry


class JournalEntryForm(forms.ModelForm):
    class Meta:
        model = JournalEntry
        fields = ('user_interpretation', 'reflection')
        widgets = {
            'user_interpretation': forms.Textarea(attrs={'class': 'form-control', 'rows': 6}),
            'reflection': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }