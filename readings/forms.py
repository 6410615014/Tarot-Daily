from django import forms
from django.utils.translation import gettext_lazy as _

from cards.models import Card


from .models import Reading


class ReadingQuestionForm(forms.Form):
    question = forms.CharField(
        label=_('Your question'),
        max_length=255,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': _('What do you want clarity on today?')}),
    )
    question_category = forms.ChoiceField(
        label=_('Question category'),
        choices=Reading.QUESTION_CATEGORY_CHOICES,
        initial=Reading.CATEGORY_GENERAL,
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    question_subcategory = forms.ChoiceField(
        label=_('Question subcategory'),
        choices=[],
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        category = self.initial.get('question_category', Reading.CATEGORY_GENERAL)
        if self.data:
            category = self.data.get('question_category', category)

        allowed_ids = Reading.CATEGORY_SUBCATEGORY_MAP.get(category, Reading.CATEGORY_SUBCATEGORY_MAP[Reading.CATEGORY_GENERAL])
        allowed_set = set(allowed_ids)
        filtered_choices = [
            (value, label)
            for value, label in Reading.QUESTION_SUBCATEGORY_CHOICES
            if value in allowed_set
        ]
        self.fields['question_subcategory'].choices = filtered_choices
        if filtered_choices:
            self.fields['question_subcategory'].initial = filtered_choices[0][0]

    def clean(self):
        cleaned = super().clean()
        category = cleaned.get('question_category') or Reading.CATEGORY_GENERAL
        subcategory = cleaned.get('question_subcategory')
        allowed_list = Reading.CATEGORY_SUBCATEGORY_MAP.get(category, [])
        allowed = set(allowed_list)

        # Fallback: if UI fails to provide subcategory, select the first valid subcategory.
        if not subcategory and allowed_list:
            cleaned['question_subcategory'] = allowed_list[0]
            subcategory = cleaned['question_subcategory']

        if subcategory and subcategory not in allowed:
            self.add_error('question_subcategory', _('This subcategory does not match the selected category.'))
        return cleaned


class TrainingModeForm(forms.Form):
    user_interpretation = forms.CharField(
        label=_('Write your interpretation'),
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 6}),
    )
    reflection = forms.CharField(
        label=_('Reflection'),
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
    )


def build_card_field(position_id):
    return forms.ModelChoiceField(
        queryset=Card.objects.all(),
        label=_('Select Card'),
        widget=forms.Select(attrs={'class': 'form-select card-selector', 'data-position': str(position_id)}),
        empty_label=_('Choose a card'),
    )