from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count
from django.utils import timezone
from datetime import datetime, timedelta
import json
from bookings.models import Booking
from payments.models import Payment
from rooms.models import Room
from customers.models import Customer

@login_required
def reports_dashboard(request):
    today = timezone.now().date()
    
    total_revenue = Payment.objects.filter(status='completed').aggregate(Sum('amount'))['amount__sum'] or 0
    total_bookings = Booking.objects.count()
    total_customers = Customer.objects.count()
    total_rooms = Room.objects.count()
    
    context = {
        'total_revenue': total_revenue,
        'total_bookings': total_bookings,
        'total_customers': total_customers,
        'total_rooms': total_rooms,
        'current_tab': 'overview',
    }
    return render(request, 'reports/dashboard.html', context)

@login_required
def revenue_report(request):
    total_revenue = Payment.objects.filter(status='completed').aggregate(Sum('amount'))['amount__sum'] or 0
    context = {
        'total_revenue': total_revenue,
        'current_tab': 'revenue',
    }
    return render(request, 'reports/revenue_report.html', context)

@login_required
def occupancy_report(request):
    total_rooms = Room.objects.count()
    occupied_rooms = Booking.objects.filter(status__in=['confirmed', 'checked_in']).values('room').distinct().count()
    context = {
        'total_rooms': total_rooms,
        'occupied_rooms': occupied_rooms,
        'current_tab': 'occupancy',
    }
    return render(request, 'reports/occupancy_report.html', context)

@login_required
def booking_report(request):
    total_bookings = Booking.objects.count()
    context = {
        'total_bookings': total_bookings,
        'current_tab': 'bookings',
    }
    return render(request, 'reports/booking_report.html', context)

@login_required
def customer_report(request):
    total_customers = Customer.objects.count()
    context = {
        'total_customers': total_customers,
        'current_tab': 'customers',
    }
    return render(request, 'reports/customer_report.html', context)
