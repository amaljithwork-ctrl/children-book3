import re

from django import forms

from .models import ContactMessage


class ContactForm(forms.ModelForm):
    # Hidden "honeypot": real visitors never see it, bots tend to fill it in
    website = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'tabindex': '-1', 'autocomplete': 'off'}),
    )

    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'phone', 'message']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'ct-input', 'placeholder': 'Your name', 'autocomplete': 'name',
            }),
            'email': forms.EmailInput(attrs={
                'class': 'ct-input', 'placeholder': 'you@example.com', 'autocomplete': 'email',
            }),
            'phone': forms.TextInput(attrs={
                'class': 'ct-input', 'placeholder': '+91 98765 43210', 'autocomplete': 'tel', 'inputmode': 'tel',
            }),
            'message': forms.Textarea(attrs={
                'class': 'ct-input ct-textarea', 'placeholder': 'How can we help you?', 'rows': 5,
            }),
        }

    def clean_name(self):
        name = ' '.join(self.cleaned_data['name'].split())      # one line, single spaces
        if len(name) < 2:
            raise forms.ValidationError('Please enter your name.')
        return name

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()
        if not phone:
            return ''                                             # the phone number is optional
        digits = re.sub(r'\D', '', phone)
        if not re.fullmatch(r'[0-9+()\-\s.]+', phone) or not 6 <= len(digits) <= 15:
            raise forms.ValidationError('Please enter a valid phone number.')
        return phone

    def clean_message(self):
        message = self.cleaned_data['message'].strip()
        if len(message) < 10:
            raise forms.ValidationError('Please write a little more (at least 10 characters).')
        return message
