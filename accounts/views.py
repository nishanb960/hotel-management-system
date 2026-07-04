import random
import string
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.conf import settings
from accounts.models import CustomUser

from .models import UserProfile, PasswordResetOtp, ActivityLog
from .forms import (
    CustomUserCreationForm,
    CustomAuthenticationForm,
    UserProfileForm,
    ExtendedProfileForm,
    CustomPasswordChangeForm,
    ResetPasswordForm
)

User = get_user_model()

def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard:redirect')

    form = CustomUserCreationForm(request.POST or None)

    if request.method == 'POST':
        if form.is_valid():
            user = form.save()

            UserProfile.objects.create(user=user)

            ActivityLog.objects.create(
                user=user,
                action='Account Registration',
                ip_address=request.META.get('REMOTE_ADDR')
            )

            messages.success(request, 'Registration successful! Please login.')
            return redirect('accounts:login')

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard:redirect')

    form = CustomAuthenticationForm(request, data=request.POST or None)

    if request.method == "POST":
        if form.is_valid():
            email = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            remember_me = form.cleaned_data.get('remember_me')

            user = authenticate(request, username=email, password=password)

            if user is not None:
                login(request, user)

                if not remember_me:
                    request.session.set_expiry(0)

                ActivityLog.objects.create(
                    user=user,
                    action='User Login',
                    ip_address=request.META.get('REMOTE_ADDR')
                )

                messages.success(request, f'Welcome back, {user.first_name}!')

                if hasattr(user, "is_admin") and user.is_admin():
                    return redirect('dashboard:admin_dashboard')
                elif hasattr(user, "is_receptionist") and user.is_receptionist():
                    return redirect('dashboard:reception_dashboard')
                else:
                    return redirect('dashboard:customer_dashboard')

        messages.error(request, 'Invalid email or password')

    return render(request, 'accounts/login.html', {'form': form})



@login_required
def custom_logout_view(request):
    logout(request)
    messages.success(request, "You have been successfully logged out.")
    return redirect('home') 


@login_required
def profile_view(request):
    user = request.user
    profile, created = UserProfile.objects.get_or_create(user=user)

    return render(request, 'accounts/profile.html', {
        'user': user,
        'profile': profile
    })


@login_required
def edit_profile_view(request):
    user = request.user
    profile, created = UserProfile.objects.get_or_create(user=user)

    user_form = UserProfileForm(request.POST or None, request.FILES or None, instance=user)
    profile_form = ExtendedProfileForm(request.POST or None, instance=profile)

    if request.method == 'POST':
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()

            ActivityLog.objects.create(
                user=user,
                action='Profile Updated',
                ip_address=request.META.get('REMOTE_ADDR')
            )

            messages.success(request, 'Profile updated successfully!')
            return redirect('accounts:profile')

    return render(request, 'accounts/edit_profile.html', {
        'user_form': user_form,
        'profile_form': profile_form
    })


@login_required
def change_password_view(request):
    form = CustomPasswordChangeForm(user=request.user, data=request.POST or None)

    if request.method == 'POST':
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)

            ActivityLog.objects.create(
                user=user,
                action='Password Changed',
                ip_address=request.META.get('REMOTE_ADDR')
            )

            messages.success(request, 'Password changed successfully!')
            return redirect('accounts:profile')

    return render(request, 'accounts/change_password.html', {'form': form})



def forgot_password_view(request):
    form = ResetPasswordForm(request.POST or None)

    if request.method == 'POST':
        if form.is_valid():
            email = form.cleaned_data['email']

            try:
                user = User.objects.get(email=email)

                otp = ''.join(random.choices(string.digits, k=6))

                PasswordResetOtp.objects.create(user=user, otp=otp)

                send_mail(
                    'Password Reset OTP',
                    f'Your OTP is: {otp}. Valid for 10 minutes.',
                    settings.DEFAULT_FROM_EMAIL,
                    [email],
                    fail_silently=False,
                )

                request.session['reset_email'] = email
                messages.success(request, 'OTP sent to your email.')
                return redirect('accounts:reset_password')

            except User.DoesNotExist:
                messages.error(request, 'No account found with this email.')

    return render(request, 'accounts/forgot_password.html', {'form': form})



def reset_password_view(request):
    email = request.session.get('reset_email')

    if not email:
        return redirect('accounts:forgot_password')

    form = ResetPasswordForm(request.POST or None)

    if request.method == 'POST':
        if form.is_valid():
            otp = form.cleaned_data['otp']
            new_password = form.cleaned_data['new_password']

            try:
                user = User.objects.get(email=email)

                otp_obj = PasswordResetOtp.objects.filter(
                    user=user,
                    otp=otp,
                    is_used=False
                ).latest('created_at')

                if otp_obj.is_valid():
                    user.set_password(new_password)
                    user.save()

                    otp_obj.is_used = True
                    otp_obj.save()

                    del request.session['reset_email']

                    ActivityLog.objects.create(
                        user=user,
                        action='Password Reset via OTP',
                        ip_address=request.META.get('REMOTE_ADDR')
                    )

                    messages.success(request, 'Password reset successful!')
                    return redirect('accounts:login')

                messages.error(request, 'OTP expired or invalid.')

            except (User.DoesNotExist, PasswordResetOtp.DoesNotExist):
                messages.error(request, 'Invalid OTP.')

    return render(request, 'accounts/reset_password.html', {'form': form})