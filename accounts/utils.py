from django.core.mail import send_mail
from django.conf import settings
from.models import UserActivityLog

def log_user_activity(user, action, request):
    UserActivityLog.objects.create(
        user=user,
        action=action,
        ip_address=request.META.get('REMOTE_ADDR'),
        user_agent=request.META.get('HTTP_USER_AGENT')
    )
    
def send_notifiaction_email(subject, message , recipient_list):
    send_mail(
        subject,
        message,
        settings.EMAIL_HOST_USER,
        recipient_list,
        fail_silently =True
    )