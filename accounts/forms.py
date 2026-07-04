from django import forms
from django.contrib.auth.forms import UserCreationForm,AuthenticationForm,PasswordChangeForm
from django.contrib.auth import get_user_model
from django.core.validators import RegexValidator
from.models import UserProfile


    
    
class CustomUserCreationForm(UserCreationForm):
    email=forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class':'form-control',
            'placeholder':'Enter your email'
        })
        
        
    )
    first_name=forms.CharField(
        required=True,
        widget=forms.TextInput(attrs={
            'class':'form-control',
            'placeholder':'Enter your first name'
        })
    )
    
    last_name=forms.CharField(
        required=True,
        widget=forms.TextInput(attrs={
            'class':'form-control',
            'placeholder':'Enter your last name'
        })
    )
    phone=forms.CharField(
        required=True,
        validators=[RegexValidator(r'^\+?1?\d{9,15}$', 'Enter a valid phone number')],
        widget=forms.TextInput(attrs={
            'class':'form-control',
            'placeholder':'Enter your phone number'
        })
    )
    
    role=forms.ChoiceField(
        choices=[('customer', 'Customer')],
        initial='customer',
        widget=forms.HiddenInput()
    )
        
    
    class Meta:
        model:super
        fields=['email','first_name','last_name','phone','password1','password2']
        
        def __init__(self,*args, **kwargs):
            super().__init__(*args,**kwargs)
            self.fields['password1'].widgets.attrs.update({
                'class':'form-control',
                'placeholder':'Enter password'
            })
            
        def save(self,commit=True):
            user=super().save(commit=False)
            user.username=self.cleaned_data['email']
            user.email=self.cleaned_data['email']
            if commit:
                user.save()
                return user
            
    
class CustomAuthenticationForm(AuthenticationForm):
        user=forms.EmailField(
            widget=forms.EmailInput(attrs={
                'class':'form-control',
                'placeholder':'Enter your password',
                'autocomplete':'current-password'
            })
        )
        
        remember_me=forms.BooleanField(
            required=False,
            widget=forms.CheckboxInput(attrs={
                'class':'form-check-input'
            })
        )
            
    
class UserProfileForm(forms.ModelForm):
        
    class  Meta:
        model:super
        fields=['first_name','last_name','phone','address','profile_image', 'date_of_birth']
        widgets={
            'first_name': forms.TextInput(attrs={'class':'form-control'}),
            'last_name':forms.TextInput(attrs={'class':'from-control'}),
            'phone':forms.TextInput(attrs={'class':'form-control','rows':3}),
            'address':forms.Textarea(attrs={'class':'form-control'}),
            'profile_image':forms.FileInput(attrs={'class':'from-control'}),
            'date_of_birth':forms.DateInput(attrs={'class':'form-control', 'type':'date'}),
        }
    
class ExtendedProfileForm(forms.ModelForm):
        class Meta:
            model:UserProfile
            fields = ['id_proof_type', 'id_proof_number', 'nationality', 'emergency_contact_name', 'emergency_contact_phone']
            widgets={
                'id_proof_type':forms.TextInput(attrs={'class':'form-control'}),
                'id_proof_number':forms.TextInput(attrs={'class':'from-control'}),
                'nationality':forms.TextInput(attrs={'class':'form-control'}),
                'emergency_contact_name':forms.TextInput(attrs={'class':'form-control'}),
                'emergency_contact_phone':forms.TextInput(attrs={'class':'from-control'}),
            }
            
    
class CustomPasswordChangeForm(PasswordChangeForm):
        old_password=forms.CharField(
            widget=forms.PasswordInput(attrs={
                'class':'form-control',
                'placeholder':'current password'
            })
        )
        
        new_password1=forms.CharField(
            widget=forms.PasswordInput(attrs={
                'class':'form-control',
                'placeholder':'New password'
            })
        )
        
class ResetPasswordForm(forms.Form):
            otp=forms.CharField(
                max_length=20,
                widget=forms.TextInput(attrs={
                    'class':'form-control',
                    'placeholder':'Enter OTP'
                })
            )
            
            new_password=forms.CharField(
                widget=forms.PasswordInput(attrs={
                    'class':'form-control',
                    'placeholder':'New password'
                })
            )
            
            confirm_password=forms.CharField(
                widget=forms.PasswordInput(attrs={
                    'class':'form-control',
                    'placeholder':'confirm password'
                })
            )
            
            def clean(self):
                cleaned_data=super().clear()
                new_password=cleaned_data.get('New password')
                confirm_password= cleaned_data.get('confirm password')
                
                if new_password and confirm_password!=confirm_password:
                    raise forms.ValidationError("Password don't match")
                return cleaned_data

            