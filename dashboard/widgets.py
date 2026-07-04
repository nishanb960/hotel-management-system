from django import template
from django.db.models import Sum, Count
from datetime import datetime, timedelta
from bookings.models import Booking
from payments.models import Payment
from rooms.models import Room
register = template.Library()

@register.inclusion_tag('dashboard/widgets/revenue_chart.html')
def revenue_widget():
    today = datetime.now().date()
    last_7_days = [today - timedelta(days=i) for i in range(6, -1, -1)]
    
    revenue_data = []
    for day in last_7_days:
        daily_revenue = Payment.objects.filter(
            status='completed',
            payment_date__date=day
        ).aggregate(Sum('amount'))['amount__sum'] or 0
        revenue_data.append({
            'date': day.strftime('%a'),
            'amount': float(daily_revenue)
        })
    
    return {'revenue_data': revenue_data}

@register.inclusion_tag('dashboard/widgets/occupancy_gauge.html')
def occupancy_widget():
    total_rooms = Room.objects.count()
    occupied_rooms = Room.objects.filter(status='occupied').count()
    occupancy_rate = (occupied_rooms / total_rooms * 100) if total_rooms > 0 else 0
    
    return {
        'occupancy_rate': round(occupancy_rate),
        'occupied_rooms': occupied_rooms,
        'total_rooms': total_rooms
    }