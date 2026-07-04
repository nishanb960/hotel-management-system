
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from .forms import UserProfileForm, NotificationSettingsForm

@login_required
def settings_dashboard(request):
    
    context = {
        'active_tab': 'dashboard',
    }
    return render(request, 'settings/settings.html', context)

@login_required
def profile_settings(request):
    
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('settings:profile')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserProfileForm(instance=request.user)
    
    context = {
        'active_tab': 'profile',
        'form': form,
    }
    return render(request, 'settings/profile.html', context)

@login_required
def security_settings(request):
    
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Password changed successfully!')
            return redirect('settings:security')
    else:
        form = PasswordChangeForm(request.user)
    
    context = {
        'active_tab': 'security',
        'form': form,
    }
    return render(request, 'settings/security.html', context)

@login_required
def notification_settings(request):
    
    if request.method == 'POST':
        form = NotificationSettingsForm(request.POST)
        if form.is_valid():
            
            request.session['notification_settings'] = form.cleaned_data
            messages.success(request, 'Notification settings updated successfully!')
            return redirect('settings:notifications')
    else:
        
        initial = request.session.get('notification_settings', {})
        form = NotificationSettingsForm(initial=initial)
    
    context = {
        'active_tab': 'notifications',
        'form': form,
    }
    return render(request, 'settings/notifications.html', context)

@login_required
def general_settings(request):
    
    context = {
        'active_tab': 'general',
    }
    return render(request, 'settings/general.html', context)

@login_required
def update_profile(request):
    
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
        else:
            messages.error(request, 'Please correct the errors below.')
        return redirect('settings:profile')
    
    return redirect('settings:profile')

@login_required
def change_password(request):
    
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Password changed successfully!')
        else:
            messages.error(request, 'Please correct the errors below.')
        return redirect('settings:security')
    
    return redirect('settings:security')