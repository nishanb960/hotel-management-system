import requests
from django.conf import settings

class WhatsAppService:
    API_URL = "https://graph.facebook.com/v17.0/{}/messages".format(settings.WHATSAPP_PHONE_ID)
    
    @staticmethod
    def send_booking_confirmation(booking):
        message = f"""🏨 *The Dwarika's Hotel - Booking Confirmation*

Dear {booking.user.get_full_name()},

Your booking has been confirmed!

📋 *Booking ID:* {booking.booking_id}
🛏️ *Room:* {booking.room.room_number} - {booking.room.get_room_type_display()}
📅 *Check-in:* {booking.check_in.strftime('%d %B %Y')}
📅 *Check-out:* {booking.check_out.strftime('%d %B %Y')}
💰 *Total Amount:* रु {booking.total_price}

We look forward to welcoming you!

Need assistance? Call us at +9779819741130
"""
        WhatsAppService.send_message(booking.user.phone, message)
    
    @staticmethod
    def send_message(phone_number, message):
        headers = {
            "Authorization": f"Bearer {settings.WHATSAPP_ACCESS_TOKEN}",
            "Content-Type": "application/json",
        }
        
        data = {
            "messaging_product": "whatsapp",
            "to": phone_number,
            "type": "text",
            "text": {"body": message}
        }
        
        try:
            response = requests.post(WhatsAppService.API_URL, headers=headers, json=data)
            return response.json()
        except Exception as e:
            print(f"WhatsApp error: {e}")
            return None