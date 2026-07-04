from django.contrib import admin
from .models import Customer, CustomerDocument, CustomerFeedback

class CustomerDocumentInline(admin.TabularInline):
    model = CustomerDocument
    extra = 1

class CustomerFeedbackInline(admin.TabularInline):
    model = CustomerFeedback
    extra = 0

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['customer_id', 'full_name', 'email', 'phone', 'membership_type', 'total_spent', 'is_active']
    list_filter = ['membership_type', 'is_active', 'is_verified', 'created_at']
    search_fields = ['customer_id', 'user__first_name', 'user__last_name', 'user__email', 'phone']
    readonly_fields = ['customer_id', 'total_spent', 'total_bookings', 'membership_points', 'created_at', 'updated_at']
    inlines = [CustomerDocumentInline, CustomerFeedbackInline]
    
    fieldsets = (
        ('Personal Information', {
            'fields': ('customer_id', 'user', 'phone', 'alternate_phone', 'address', 'city', 'state', 'country', 'postal_code')
        }),
        ('Identification', {
            'fields': ('id_proof_type', 'id_proof_number', 'id_proof_image')
        }),
        ('Membership', {
            'fields': ('membership_type', 'membership_points', 'total_spent', 'total_bookings')
        }),
        ('Preferences & Notes', {
            'fields': ('preferences', 'special_notes')
        }),
        ('Dates', {
            'fields': ('date_of_birth', 'anniversary_date', 'last_visit')
        }),
        ('Status', {
            'fields': ('is_active', 'is_verified')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

@admin.register(CustomerDocument)
class CustomerDocumentAdmin(admin.ModelAdmin):
    list_display = ['customer', 'document_type', 'document_number', 'expiry_date', 'uploaded_at']
    list_filter = ['document_type', 'expiry_date']
    search_fields = ['customer__user__first_name', 'customer__user__last_name', 'document_number']

@admin.register(CustomerFeedback)
class CustomerFeedbackAdmin(admin.ModelAdmin):
    list_display = ['customer', 'rating', 'title', 'is_published', 'created_at']
    list_filter = ['rating', 'is_published', 'created_at']
    search_fields = ['customer__user__first_name', 'customer__user__last_name', 'title', 'feedback']