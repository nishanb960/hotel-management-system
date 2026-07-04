from django.db import models

class HotelSetting(models.Model):
    hotel_name = models.CharField(max_length=200)
    hotel_logo = models.ImageField(upload_to='settings/', blank=True, null=True)
    hotel_phone = models.CharField(max_length=20)
    hotel_email = models.EmailField()
    hotel_address = models.TextField()
    check_in_time = models.TimeField(default='14:00')
    check_out_time = models.TimeField(default='11:00')
    cancellation_policy = models.TextField()
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2, default=10.00)
    
    def __str__(self):
        return self.hotel_name
    
    class Meta:
        verbose_name_plural = "Hotel Settings"