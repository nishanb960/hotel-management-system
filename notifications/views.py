# notifications/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Notification

@login_required
def notification_list(request):
    
    notifications = Notification.objects.filter(user=request.user)
    
    
    status_filter = request.GET.get('status', '')
    if status_filter == 'unread':
        notifications = notifications.filter(is_read=False)
    elif status_filter == 'read':
        notifications = notifications.filter(is_read=True)
    
    
    search_query = request.GET.get('search', '')
    if search_query:
        notifications = notifications.filter(
            Q(title__icontains=search_query) |
            Q(message__icontains=search_query) |
            Q(notification_type__icontains=search_query)
        )
    
    
    paginator = Paginator(notifications, 20)
    page_number = request.GET.get('page')
    notifications_page = paginator.get_page(page_number)
    
    
    total_notifications = Notification.objects.filter(user=request.user).count()
    unread_count = Notification.objects.filter(user=request.user, is_read=False).count()
    
    context = {
        'notifications': notifications_page,
        'total_count': total_notifications,
        'unread_count': unread_count,
        'status_filter': status_filter,
        'search_query': search_query,
    }
    
    return render(request, 'notifications/notification_list.html', context)

@login_required
def notification_detail(request, pk):
    
    notification = get_object_or_404(Notification, pk=pk, user=request.user)
    
    
    if not notification.is_read:
        notification.mark_as_read()
    
    context = {
        'notification': notification,
    }
    
    return render(request, 'notifications/notification_detail.html', context)

@login_required
def mark_as_read(request, pk):
    
    notification = get_object_or_404(Notification, pk=pk, user=request.user)
    notification.mark_as_read()
    messages.success(request, 'Notification marked as read.')
    
    next_url = request.GET.get('next', 'notifications:notification_list')
    return redirect(next_url)

@login_required
def mark_all_as_read(request):
    
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    messages.success(request, 'All notifications marked as read.')
    return redirect('notifications:notification_list')

@login_required
def delete_notification(request, pk):
    
    notification = get_object_or_404(Notification, pk=pk, user=request.user)
    
    if request.method == 'POST':
        notification.delete()
        messages.success(request, 'Notification deleted.')
        return redirect('notifications:notification_list')
    
    return render(request, 'notifications/notification_delete.html', {'notification': notification})