import requests
from django.conf import settings

class EsewaService:
    @staticmethod
    def create_payment_data(booking):
        return {
            "amount": str(booking.pending_amount),
            "tax_amount": "0",
            "total_amount": str(booking.pending_amount),
            "transaction_uuid": booking.booking_id,
            "product_code": settings.ESEWA_PRODUCT_CODE,
            "success_url": settings.ESEWA_SUCCESS_URL,
            "failure_url": settings.ESEWA_FAILURE_URL,
        }

    @staticmethod
    def verify_payment(transaction_uuid):

        url = settings.ESEWA_VERIFY_URL

        payload = {
            "transaction_uuid": transaction_uuid,
            "product_code": settings.ESEWA_PRODUCT_CODE,
        }

        response = requests.post(
            url,
            json=payload
        )

        return response.json()