from django.db import models
from django.conf import settings
from django.utils import timezone
import uuid

class Customer(models.Model):
    
    ID_PROOF_TYPES = (
        ('passport', 'Passport'),
        ('id_card', 'National ID Card'),
        ('driving_license', 'Driving License'),
        ('voter_id', 'Voter ID'),
    )
    
    MEMBERSHIP_TYPES = (
        ('regular', 'Regular'),
        ('silver', 'Silver'),
        ('gold', 'Gold'),
        ('platinum', 'Platinum'),
    )
    
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='customer_profile')
    customer_id = models.CharField(max_length=20, unique=True, editable=False)
    

    phone = models.CharField(max_length=15)
    alternate_phone = models.CharField(max_length=15, blank=True, null=True)
    address = models.TextField()
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, default='USA')
    postal_code = models.CharField(max_length=20, blank=True)
    
    
    id_proof_type = models.CharField(max_length=20, choices=ID_PROOF_TYPES)
    id_proof_number = models.CharField(max_length=100)
    id_proof_image = models.ImageField(upload_to='customer_ids/', blank=True, null=True)
    

    membership_type = models.CharField(max_length=20, choices=MEMBERSHIP_TYPES, default='regular')
    membership_points = models.IntegerField(default=0)
    total_spent = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_bookings = models.IntegerField(default=0)
    

    preferences = models.TextField(blank=True, help_text="Room preferences, dietary restrictions, etc.")
    special_notes = models.TextField(blank=True, help_text="Special notes about the customer")
    

    date_of_birth = models.DateField(null=True, blank=True)
    anniversary_date = models.DateField(null=True, blank=True)
    last_visit = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    is_active = models.BooleanField(default=True)
    is_verified = models.BooleanField(default=False)
    
    class Meta:
        db_table = 'customers'
        verbose_name_plural = 'Customers'
        ordering = ['-created_at']
    
    def save(self, *args, **kwargs):
        if not self.customer_id:
            
            import random
            self.customer_id = f"CUS{timezone.now().strftime('%Y%m')}{random.randint(1000, 9999)}"
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.customer_id}"
    
    @property
    def full_name(self):
        return self.user.get_full_name()
    
    @property
    def email(self):
        return self.user.email
    
    def update_stats(self):
    
        from bookings.models import Booking
        from payments.models import Payment
        
        bookings = Booking.objects.filter(user=self.user, status='checked_out')
        self.total_bookings = bookings.count()
        self.total_spent = Payment.objects.filter(
            user=self.user, 
            status='completed'
        ).aggregate(models.Sum('amount'))['amount__sum'] or 0
        
        
        if self.total_spent >= 10000:
            self.membership_type = 'platinum'
        elif self.total_spent >= 5000:
            self.membership_type = 'gold'
        elif self.total_spent >= 2000:
            self.membership_type = 'silver'
        else:
            self.membership_type = 'regular'
        
        
        self.membership_points = int(self.total_spent / 10)
        
        self.save()

class CustomerDocument(models.Model):
   
    DOCUMENT_TYPES = (
        ('passport', 'Passport'),
        ('visa', 'Visa'),
        ('id_card', 'ID Card'),
        ('driver_license', 'Driver License'),
        ('other', 'Other'),
    )
    
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='documents')
    document_type = models.CharField(max_length=20, choices=DOCUMENT_TYPES)
    document_number = models.CharField(max_length=100)
    document_file = models.FileField(upload_to='customer_documents/')
    expiry_date = models.DateField(null=True, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'customer_documents'
    
    def __str__(self):
        return f"{self.customer.full_name} - {self.get_document_type_display()}"

class CustomerFeedback(models.Model):
    
    RATING_CHOICES = (
        (1, '1 - Poor'),
        (2, '2 - Fair'),
        (3, '3 - Good'),
        (4, '4 - Very Good'),
        (5, '5 - Excellent'),
    )
    
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='feedbacks')
    booking = models.ForeignKey('bookings.Booking', on_delete=models.CASCADE, related_name='feedbacks', null=True, blank=True)
    rating = models.IntegerField(choices=RATING_CHOICES)
    title = models.CharField(max_length=200)
    feedback = models.TextField()
    response = models.TextField(blank=True, null=True)
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    responded_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'customer_feedback'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.customer.full_name} - Rating: {self.rating}"