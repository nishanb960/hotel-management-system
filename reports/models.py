from django.db import models

class Report(models.Model):
    REPORT_TYPES = (
        ('revenue', 'Revenue Report'),
        ('booking', 'Booking Report'),
        ('occupancy', 'Occupancy Report'),
    )
    
    report_type = models.CharField(max_length=20, choices=REPORT_TYPES)
    start_date = models.DateField()
    end_date = models.DateField()
    generated_by = models.CharField(max_length=100)
    file_path = models.CharField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.get_report_type_display()} - {self.start_date} to {self.end_date}"