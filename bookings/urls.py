from django.urls import path
from . import views

app_name = 'bookings'

urlpatterns = [
    path('', views.booking_list, name='booking_list'),
    path('<int:pk>/', views.booking_detail, name='booking_detail'),
    path('create/', views.booking_create, name='booking_create'),
    path('<int:pk>/update-status/', views.booking_update_status, name='booking_update_status'),
    path('<int:pk>/cancel/', views.booking_cancel, name='booking_cancel'),
    path('<int:pk>/invoice/', views.generate_invoice, name='generate_invoice'),
    path('check-room/', views.check_room, name='check_room'),
]
