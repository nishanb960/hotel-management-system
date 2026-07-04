from django.db import models
from django.contrib.auth.models import AbstractBaseUser,BaseUserManager,PermissionsMixin
from django.utils import timezone
from django.utils.translation import gettext_lazy as __

class CustomUserManager(BaseUserManager):
    def create_user(self,email,password=None,**extra_fields):
        if not email:
            raise ValueError(('The Email must be set'))
        
        email= self.normalize_email(email)
        user=self.model(email=email,**extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    
    def create_superuser(self,email,password=None,**extra_fields):
        extra_fields.setdefault('is_staff',True)
        extra_fields.setdefault('is_superuser',True)
        extra_fields.setdefault('is_active',True)
        extra_fields.setdefault('role', 'admin')
        
        if extra_fields.get('is_staff') is not True:
            raise ValueError('superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('superuser must have is_superuser=True.')
        
        return self.create_user(email,password,**extra_fields)
    
   
#custom user model
    
class CustomUser(AbstractBaseUser,PermissionsMixin):
        ROLE_CHOICES=[
            ('admin', 'Admin'),
            ('receptionist', 'Receptionist'),
            ('customer', 'Customer'),
        ]

        
        username=models.CharField(
            max_length=20,
            unique=True,
            blank=True,
            null=True
            )
        email=models.EmailField (
        unique=True)
        
        objects = CustomUserManager()
        
        role=models.CharField(
            max_length=20,
            choices=ROLE_CHOICES,
            default='customer'
            )
        
        phone=models.CharField(
            max_length=10,
            blank=True,
            null=True)
        
        address=models.TextField(
            blank=True,
            null=True)
        
        profile_image=models.ImageField(
            upload_to='profiles/',
            blank=True,
            null=True)
        
        date_of_birth = models.DateField(blank=True, null=True)
        
        is_email_verfied=models.BooleanField(
            default=False)
        
        email_verification_token=models.CharField(
            max_length=30,
            blank=True,
            null=True)
        
        password_reset_token=models.CharField(
            max_length=20,
            blank=True,
            null=True)
        
        password_reset_expires=models.DateTimeField(
            blank=True,
            null=True)
        
        is_staff=models.BooleanField(
            default=False)
        
        is_active=models.BooleanField(
            default=False)
        
        created_at=models.DateTimeField(
            auto_now_add=True)
        
        updated_at=models.DateTimeField(
            auto_now=True)
        
        USERNAME_FIELD='email'
        REQUIRED_FIELDS=['username']
        
def is_admin(self):
        return self.role == 'admin'
    
def is_receptionist(self):
        return self.role == 'receptionist'
    
def is_customer(self):
        return self.role == 'customer'
    
def get_role_display(self):
        return dict(self.ROLE_CHOICES).get(self.role, 'Customer')
    
def __str__(self):
        return f"{self.username} - {self.get_role_display()}"
            
class UserProfile(models.Model):
    user=models.OneToOneField(
        CustomUser, 
        on_delete=models.CASCADE,
        related_name='profile')
                
    id_proof_type=models.CharField( max_length=50,blank=True,null=True)
    id_proof_number=models.CharField(max_length=50,blank=True,null=True)
    id_proof_images=models.ImageField(upload_to='id_proofs/',blank=True,null=True)
                
    nationality=models.CharField( max_length=50,blank=True,null=True)
    
    emergency_contact_name=models.CharField( max_length=50,blank=True,null=True)
    emergency_contact_name=models.CharField(max_length=10,blank=True,null=True)
                
    preferences=models.TextField(blank=True,null=True)
                
    def __str__(self):
                return f"profile of {self.user.get_full_name}"
                
                
class ActivityLog(models.Model):
    user=models.ForeignKey(CustomUser, on_delete=models.CASCADE,related_name='activities')
    action=models.CharField(max_length=200)
    ip_address=models.GenericIPAddressField(blank=True,null=True)
    timestamp=models.DateTimeField(default=timezone.now)
    details=models.TextField(blank=True,null=True)
            
    class  Meta:
        ordering=['-timestamp']
                
        def __str__(self):
                    return f"{self.user.email}-{self.action}"
                
                
class PasswordResetOtp(models.Model):
            user=models.ForeignKey(CustomUser, on_delete=models.CASCADE, )
            Otp=models.CharField(max_length=6)
            created_at=models.DateTimeField(auto_now_add=True)
            is_generate=models.BooleanField(default=False)
            
            def is_valid(self):
                from datetime import timedelta
                expiry_time=self.created_at + timedelta(minutes=10)
                return not self.is_generate and timezone.now() <=expiry_time
            
        