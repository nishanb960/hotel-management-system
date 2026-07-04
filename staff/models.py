from django.db import models
from django.conf import settings

class Staff(models.Model):
    POSITIONS = (
        ('manager', 'Manager'),
        ('receptionist', 'Receptionist'),
        ('housekeeping', 'Housekeeping'),
        ('maintenance', 'Maintenance'),
        ('security', 'Security'),
        ('chef', 'Chef'),
        ('waiter', 'Waiter'),
    )
    
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='staff_profile')
    position = models.CharField(max_length=50, choices=POSITIONS)
    salary = models.DecimalField(max_digits=10, decimal_places=2)
    hire_date = models.DateField()
    emergency_contact = models.CharField(max_length=15)
    emergency_contact_name = models.CharField(max_length=100)
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.get_position_display()}"