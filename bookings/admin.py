from django.contrib import admin
from.models import Booking, BookingHistory

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['booking_id', 'user', 'room', 'check_in', 'check_out', 'total_price', 'status']
    list_filter = ['status', 'check_in', 'check_out']
    search_fields = ['booking_id', 'user__username', 'room__room_number']
    readonly_fields = ['booking_id', 'created_at', 'updated_at']
    
    
@admin.register(BookingHistory)
class BookingHistoryAdmin(admin.ModelAdmin):
    list_display=['booking', 'status', 'changed_by', 'changed_at']
    list_filter=['status', 'changed_at']