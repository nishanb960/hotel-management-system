# settings_app/forms.py
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserChangeForm

User = get_user_model()

class UserProfileForm(forms.ModelForm):
    
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email Address'})
    )
    phone = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone Number'})
    )
    address = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Address'})
    )
    
    # Username is read-only (display only)
    username = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'disabled': 'disabled'})
    )
    
    class Meta:
        model = User
        # Only include editable fields
        fields = ['username', 'email', 'phone', 'address']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Set initial values from instance
        if self.instance and self.instance.pk:
            self.fields['username'].initial = self.instance.username
            self.fields['email'].initial = self.instance.email
            if hasattr(self.instance, 'phone'):
                self.fields['phone'].initial = self.instance.phone
            if hasattr(self.instance, 'address'):
                self.fields['address'].initial = self.instance.address
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user

class NotificationSettingsForm(forms.Form):
    email_notifications = forms.BooleanField(
        required=False,
        label='Email Notifications',
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    booking_updates = forms.BooleanField(
        required=False,
        label='Booking Updates',
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    promotional_emails = forms.BooleanField(
        required=False,
        label='Promotional Emails',
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    sms_notifications = forms.BooleanField(
        required=False,
        label='SMS Notifications',
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )