
from django.db import models
from django.utils import timezone

class RoomCategory(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    base_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    capacity = models.IntegerField(default=2)
    
    class Meta:
        db_table = 'room_categories'
        verbose_name_plural = 'Room Categories'
    
    def __str__(self):
        return self.name

class Room(models.Model):
    ROOM_STATUS = (
        ('available', 'Available'),
        ('booked', 'Booked'),
        ('occupied', 'Occupied'),
        ('maintenance', 'Maintenance'),
        ('cleaning', 'Cleaning'),
    )
    
    ROOM_TYPES = (
        ('single', 'Single Room'),
        ('double', 'Double Room'),
        ('deluxe', 'Deluxe Room'),
        ('suite', 'Suite Room'),
        ('vip', 'VIP Room'),
    )
    
    room_number = models.CharField(max_length=10, unique=True)
    room_type = models.CharField(max_length=20, choices=ROOM_TYPES)
    category = models.ForeignKey(RoomCategory, on_delete=models.SET_NULL, null=True, blank=True)
    floor = models.IntegerField(default=1)
    price_per_night = models.DecimalField(max_digits=10, decimal_places=2)
    capacity = models.PositiveIntegerField(default=2)
    status = models.CharField(max_length=20, choices=ROOM_STATUS, default='available')
    
    # Features
    has_ac = models.BooleanField(default=True)
    has_wifi = models.BooleanField(default=True)
    has_tv = models.BooleanField(default=True)
    has_minibar = models.BooleanField(default=False)
    has_balcony = models.BooleanField(default=False)
    has_bathtub = models.BooleanField(default=False)
    has_pool = models.BooleanField(default=False)
    has_view = models.BooleanField(default=False)
    
    # Images
    main_image = models.ImageField(upload_to='room_images/', blank=True, null=True)
    image2 = models.ImageField(upload_to='room_images/', blank=True, null=True)
    image3 = models.ImageField(upload_to='room_images/', blank=True, null=True)
    
    description = models.TextField(blank=True)
    amenities = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'rooms'
        ordering = ['room_number']
    
    def __str__(self):
        return f"{self.room_number} - {self.get_room_type_display()}"
    
    def is_available(self, check_in, check_out):
        from bookings.models import Booking
        overlapping_bookings = Booking.objects.filter(
            room=self,
            status__in=['confirmed', 'checked_in'],
            check_in__lt=check_out,
            check_out__gt=check_in
        )
        return not overlapping_bookings.exists() and self.status == 'available'
    
    @property
    def get_amenities_list(self):
        if self.amenities:
            return [a.strip() for a in self.amenities.split(',')]
        return []
    
    @property
    def is_available_now(self):
        return self.status == 'available'