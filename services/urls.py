
from django.urls import path
from . import views

app_name = 'services'

urlpatterns = [
    path('', views.service_list, name='service_list'),
    path('<int:pk>/', views.service_detail, name='service_detail'),
    path('my-bookings/', views.my_service_bookings, name='my_bookings'),
    path('cancel/<int:pk>/', views.cancel_service_booking, name='cancel_booking'),
]