# dashboard/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.db.models import Sum, Count, Q
from django.utils import timezone
from datetime import timedelta
import json
from rooms.models import Room
from bookings.models import Booking
from customers.models import Customer
from payments.models import Payment
from accounts.decorators import admin_required, receptionist_required, customer_required
from django.contrib.auth import get_user_model
from notifications.models import Notification

User = get_user_model()

@login_required
def dashboard_redirect(request):
    
    user = request.user
    
    
    if hasattr(user, 'role'):
        if user.role == 'admin':
            return redirect('dashboard:admin_dashboard')
        elif user.role == 'receptionist':
            return redirect('dashboard:reception_dashboard')
        elif user.role == 'staff':
            return redirect('dashboard:staff_dashboard')
        else:
            return redirect('dashboard:customer_dashboard')
    else:
        
        if user.is_superuser:
            return redirect('dashboard:admin_dashboard')
        elif user.is_staff:
            return redirect('dashboard:staff_dashboard')
        else:
            return redirect('dashboard:customer_dashboard')

@login_required
@admin_required
def admin_dashboard(request):
    
    today = timezone.now().date()
    yesterday = today - timedelta(days=1)
    start_of_month = today.replace(day=1)
    
    # Room stats
    total_rooms = Room.objects.count()
    available_rooms = Room.objects.filter(status='available').count()
    occupied_rooms = Room.objects.filter(status='occupied').count()
    maintenance_rooms = Room.objects.filter(status='maintenance').count()
    
    # Customer stats
    total_customers = Customer.objects.count()
    new_customers = Customer.objects.filter(created_at__date__gte=start_of_month).count()
    
    # Booking stats
    total_bookings = Booking.objects.count()
    pending_approvals = Booking.objects.filter(status='pending').count()
    active_guests = Booking.objects.filter(status='checked_in').count()
    
    # Revenue stats
    today_revenue = Payment.objects.filter(
        status='completed',
        payment_date__date=today
    ).aggregate(Sum('amount'))['amount__sum'] or 0
    
    yesterday_revenue = Payment.objects.filter(
        status='completed',
        payment_date__date=yesterday
    ).aggregate(Sum('amount'))['amount__sum'] or 0
    
    monthly_revenue = Payment.objects.filter(
        status='completed',
        payment_date__date__gte=start_of_month
    ).aggregate(Sum('amount'))['amount__sum'] or 0
    
    total_revenue = Payment.objects.filter(
        status='completed'
    ).aggregate(Sum('amount'))['amount__sum'] or 0
    
    # Payment stats
    pending_payments = Payment.objects.filter(status='pending').count()
    
    
    today_checkins = Booking.objects.filter(check_in=today, status='confirmed').count()
    today_checkouts = Booking.objects.filter(check_out=today, status='checked_in').count()
    
    
    recent_bookings = Booking.objects.select_related('user', 'room').all().order_by('-created_at')[:10]
    
    
    booking_delta = Booking.objects.filter(created_at__date=today).count() - Booking.objects.filter(created_at__date=yesterday).count()
    revenue_delta = float(today_revenue) - float(yesterday_revenue)
    
    
    revenue_data = []
    for i in range(11, -1, -1):
        month_date = today - timedelta(days=30*i)
        month_start = month_date.replace(day=1)
        if month_start.month == 12:
            month_end = month_start.replace(year=month_start.year+1, month=1, day=1) - timedelta(days=1)
        else:
            month_end = month_start.replace(month=month_start.month+1, day=1) - timedelta(days=1)
        
        revenue = Payment.objects.filter(
            status='completed',
            payment_date__date__gte=month_start,
            payment_date__date__lte=month_end
        ).aggregate(Sum('amount'))['amount__sum'] or 0
        
        revenue_data.append({
            'month': month_start.strftime('%b %Y'),
            'revenue': float(revenue)
        })
    
    
    occupancy_data = {
        'occupied': occupied_rooms,
        'available': available_rooms,
        'maintenance': maintenance_rooms,
        'booked': Room.objects.filter(status='booked').count()
    }
    
    occupancy_rate = (occupied_rooms / total_rooms * 100) if total_rooms > 0 else 0
    
    
    pending_bookings_count = pending_approvals
    pending_payments_count = pending_payments
    notifications_count = Notification.objects.filter(user=request.user, is_read=False).count()
    
    context = {
        'total_rooms': total_rooms,
        'available_rooms': available_rooms,
        'occupied_rooms': occupied_rooms,
        'occupancy_rate': round(occupancy_rate, 1),
        'occupancy_data': occupancy_data,
        'total_customers': total_customers,
        'new_customers': new_customers,
        'total_bookings': total_bookings,
        'pending_approvals': pending_approvals,
        'active_guests': active_guests,
        'recent_bookings': recent_bookings,
        'booking_delta': booking_delta,
        'today_revenue': int(today_revenue),
        'yesterday_revenue': int(yesterday_revenue),
        'monthly_revenue': int(monthly_revenue),
        'total_revenue': int(total_revenue),
        'revenue_delta': int(revenue_delta),
        'revenue_data': json.dumps(revenue_data),
        'pending_payments': pending_payments,
        'today_checkins': today_checkins,
        'today_checkouts': today_checkouts,
        'pending_bookings_count': pending_bookings_count,
        'pending_payments_count': pending_payments_count,
        'notifications_count': notifications_count,
    }
    
    return render(request, 'dashboard/admin_dashboard.html', context)

@login_required
@receptionist_required
def reception_dashboard(request):
    
    today = timezone.now().date()
    
    today_checkins = Booking.objects.filter(
        check_in=today,
        status__in=['confirmed', 'pending']
    ).select_related('user', 'room')
    
    today_checkouts = Booking.objects.filter(
        check_out=today,
        status='checked_in'
    ).select_related('user', 'room')
    
    upcoming_bookings = Booking.objects.filter(
        check_in__gt=today,
        status='confirmed'
    ).select_related('user', 'room')[:10]
    
    available_rooms = Room.objects.filter(status='available')
    occupied_rooms = Room.objects.filter(status='occupied')
    maintenance_rooms = Room.objects.filter(status='maintenance')
    all_rooms = Room.objects.all()
    
    recent_bookings = Booking.objects.select_related('user', 'room').all().order_by('-created_at')[:10]
    pending_count = Booking.objects.filter(status='pending').count()
    
    context = {
        'today_checkins': today_checkins,
        'today_checkouts': today_checkouts,
        'upcoming_bookings': upcoming_bookings,
        'available_rooms': available_rooms,
        'occupied_rooms': occupied_rooms,
        'maintenance_rooms': maintenance_rooms,
        'all_rooms': all_rooms,
        'recent_bookings': recent_bookings,
        'checkin_count': today_checkins.count(),
        'checkout_count': today_checkouts.count(),
        'available_count': available_rooms.count(),
        'pending_count': pending_count,
    }
    return render(request, 'dashboard/reception_dashboard.html', context)

@login_required
@customer_required
def customer_dashboard(request):
    
    today = timezone.now().date()
    
    
    current_bookings = Booking.objects.filter(
        user=request.user,
        status__in=['confirmed', 'checked_in'],
        check_out__gte=today
    ).order_by('check_in').select_related('room')
    
    
    past_bookings = Booking.objects.filter(
        user=request.user,
        status__in=['checked_out', 'cancelled']
    ).order_by('-check_out')[:10].select_related('room')
    
    
    recent_bookings = Booking.objects.filter(
        user=request.user
    ).order_by('-created_at')[:5]
    
    
    total_spent = Payment.objects.filter(
        booking__user=request.user,
        status='completed'
    ).aggregate(Sum('amount'))['amount__sum'] or 0
    
    
    active_bookings = current_bookings.count()
    total_bookings = Booking.objects.filter(user=request.user).count()
    
    
    loyalty_points = int(total_spent / 1000 * 10) if total_spent > 0 else 0
    
    
    online_bookings = 0  
    offline_bookings = total_bookings
    
    current_month = today.strftime('%B')
    
    context = {
        'user': request.user,
        'current_bookings': current_bookings,
        'past_bookings': past_bookings,
        'recent_bookings': recent_bookings,
        'total_spent': total_spent,
        'active_bookings': active_bookings,
        'total_bookings': total_bookings,
        'loyalty_points': loyalty_points,
        'online_bookings': online_bookings,
        'offline_bookings': offline_bookings,
        'current_month': current_month,
    }
    return render(request, 'dashboard/customer_dashboard.html', context)

@login_required
def staff_dashboard(request):
    
    today = timezone.now().date()
    
    
    total_bookings = Booking.objects.count()
    pending_approvals = Booking.objects.filter(status='pending').count()
    today_checkins = Booking.objects.filter(check_in=today, status='confirmed').count()
    today_checkouts = Booking.objects.filter(check_out=today, status='checked_in').count()
    available_rooms = Room.objects.filter(status='available').count()
    
    
    recent_bookings = Booking.objects.select_related('user', 'room').all().order_by('-created_at')[:10]
    
    context = {
        'user': request.user,
        'total_bookings': total_bookings,
        'pending_approvals': pending_approvals,
        'today_checkins': today_checkins,
        'today_checkouts': today_checkouts,
        'available_rooms': available_rooms,
        'recent_bookings': recent_bookings,
        'dashboard_type': 'staff',
    }
    return render(request, 'dashboard/staff_dashboard.html', context)