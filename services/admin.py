
from django.contrib import admin
from .models import Service, ServiceBooking

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ['name', 'service_type', 'price', 'is_active', 'created_at']
    list_filter = ['service_type', 'is_active']
    search_fields = ['name', 'description']
    ordering = ['name']

@admin.register(ServiceBooking)
class ServiceBookingAdmin(admin.ModelAdmin):
    list_display = ['service', 'user', 'booking_date', 'status', 'total_price']
    list_filter = ['status', 'booking_date']
    search_fields = ['service__name', 'user__username']
    readonly_fields = ['total_price']