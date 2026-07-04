import hmac
import hashlib
import base64

class EsewaHelper:
    @staticmethod
    def generate_signature(total_amount, transaction_uuid, product_code, secret_key="8gBm/:&EnhH.1,q"):
      
        message = f"total_amount={total_amount},transaction_uuid={transaction_uuid},product_code={product_code}"
        signature = hmac.new(
            secret_key.encode('utf-8'),
            message.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        return signature
    
    @staticmethod
    def verify_signature(signature, total_amount, transaction_uuid, product_code):
        """
        Verify eSewa payment signature
        """
        expected_signature = EsewaHelper.generate_signature(total_amount, transaction_uuid, product_code)
        return hmac.compare_digest(signature, expected_signature)