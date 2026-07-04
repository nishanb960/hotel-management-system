from django.db.models import Count, Q
from django.utils import timezone

def sidebar_counts(request):

    context = {}
    
    if request.user.is_authenticated:
        from bookings.models import Booking
        from payments.models import Payment
        
        # Pending bookings count
        context['pending_bookings_count'] = Booking.objects.filter(
            status='pending'
        ).count()
        
        # Pending payments count
        context['pending_payments_count'] = Payment.objects.filter(
            status='pending'
        ).count()
        
        # Notifications count (if you have notifications app)
        try:
            from notifications.models import Notification
            context['notifications_count'] = Notification.objects.filter(
                user=request.user, 
                is_read=False
            ).count()
        except:
            context['notifications_count'] = 0
    
    return context