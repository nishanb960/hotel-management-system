from django.core.mail import send_mail, EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
import threading

class EmailThread(threading.Thread):
    def __init__(self, subject, html_content, recipient_list):
        self.subject = subject
        self.html_content = html_content
        self.recipient_list = recipient_list
        threading.Thread.__init__(self)

    def run(self):
        msg = EmailMultiAlternatives(
            self.subject,
            self.html_content,
            settings.DEFAULT_FROM_EMAIL,
            self.recipient_list
        )
        msg.attach_alternative(self.html_content, "text/html")
        msg.send()

class EmailService:
    @staticmethod
    def send_booking_confirmation(booking):
        context = {
            'booking': booking,
            'guest_name': booking.user.get_full_name(),
            'hotel_name': 'The Dwarika\'s Hotel',
            'check_in': booking.check_in,
            'check_out': booking.check_out,
            'room_number': booking.room.room_number,
            'total_amount': booking.total_price
        }
        
        html_content = render_to_string('emails/booking_confirmation.html', context)
        subject = f'Booking Confirmation - {booking.booking_id}'
        
        EmailThread(subject, html_content, [booking.user.email]).start()
    
    @staticmethod
    def send_checkin_reminder(booking):
        context = {
            'booking': booking,
            'guest_name': booking.user.get_full_name(),
            'check_in': booking.check_in
        }
        
        html_content = render_to_string('emails/checkin_reminder.html', context)
        subject = f'Check-in Reminder - Tomorrow at The Dwarika\'s Hotel'
        
        EmailThread(subject, html_content, [booking.user.email]).start()

    @staticmethod
    def send_payment_receipt(payment):
        context = {
            'payment': payment,
            'guest_name': payment.user.get_full_name(),
            'amount': payment.amount,
            'booking_id': payment.booking.booking_id
        }
        
        html_content = render_to_string('emails/payment_receipt.html', context)
        subject = f'Payment Receipt - {payment.payment_id}'
        
        EmailThread(subject, html_content, [payment.user.email]).start()