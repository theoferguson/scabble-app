"""
Forms for the Scrabble dictionary app.
"""
from django import forms


class WordLookupForm(forms.Form):
    """Form for looking up word definitions."""

    word = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter any word or phrase...',
            'class': 'word-input',
            'autofocus': True,
            'spellcheck': 'false',
            'autocorrect': 'off',
            'autocapitalize': 'off'
        }),
        label=''
    )
