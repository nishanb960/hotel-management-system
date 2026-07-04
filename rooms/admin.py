from django.contrib import admin
from .models import Room, RoomCategory

@admin.register(RoomCategory)
class RoomCategoryAdmin(admin.ModelAdmin):
    list_display=['name', 'base_price','capacity']
    search_fields=['name']
    
@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display=['room_number', 'room_type','price_per_night', 'status','capacity']
    list_filter=['room_type','status','has_ac', 'has_wifi']
    search_fields=['room_number', 'description']
    list_editable=['price_per_night','status']
    
    
