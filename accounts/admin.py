
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, UserProfile, ActivityLog, PasswordResetOtp

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):

    list_display = ('email', 'username', 'role', 'is_staff', 'is_active')
    ordering = ('email',)
    list_filter = ('role', 'is_staff', 'is_active')
    
    
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name', 'phone', 'address', 'profile_image', 'date_of_birth')}),
        ('Permissions', {'fields': ('role', 'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'first_name', 'last_name', 'role', 'password1', 'password2'),
        }),
    )

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    
    list_display = ['user', 'id_proof_type', 'id_proof_number', 'nationality']
    search_fields = ['user__email', 'id_proof_number']

@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    
    list_display = ['user', 'action', 'ip_address', 'timestamp']
    list_filter = ['timestamp']
    search_fields = ['user__email', 'action']
    ordering = ['-timestamp']

@admin.register(PasswordResetOtp)
class PasswordResetOtpAdmin(admin.ModelAdmin):
   
    list_display = ['user', 'Otp', 'created_at', 'is_generate']
    list_filter = ['is_generate', 'created_at']