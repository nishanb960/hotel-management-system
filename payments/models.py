from django.db import models
from django.conf import settings
from bookings.models import Booking
import uuid


class Payment(models.Model):
    PAYMENT_METHODS=(
        ('cash', 'Cash'),
        ('card', 'Credit/Debit Card'),
        ('online', 'Online Payment'),
        ('bank_transfer', 'Bank Transfer'),
        ('esewa', 'Esewa'),
        ('khalti', 'Khalti'),
    )
    PAYMENT_STATUS = (
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    )
    
    payment_id= models.CharField(max_length=20, unique=True, editable=False)
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE,related_name='payments')
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='payments')
    
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS)
    status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default='pending')
    
    transaction_id= models.CharField(max_length=100, blank=True, null=True)
    payment_date= models.DateTimeField(auto_now_add=True)
    
    card_last_four = models.CharField(max_length=4, blank=True, null=True)
    card_type = models.CharField(max_length=20, blank=True, null=True)
    
    notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'payments'
        ordering = ['-payment_date']
    
    def save(self, *args, **kwargs):
        if not self.payment_id:
            self.payment_id = f"PAY{self.booking.booking_id[-6:]}{uuid.uuid4().hex[:4].upper()}"
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.payment_id} - ${self.amount} - {self.status}"
    
    def mark_as_completed(self):
        self.status = 'completed'
        self.save()
        
        
        self.booking.advance_payment += self.amount
        self.booking.pending_amount = self.booking.total_price - self.booking.advance_payment
        self.booking.save()