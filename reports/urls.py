from django.urls import path
from . import views

app_name = 'reports'

urlpatterns = [
    path('', views.reports_dashboard, name='reports_dashboard'),
    path('revenue/', views.revenue_report, name='revenue_report'),
    path('occupancy/', views.occupancy_report, name='occupancy_report'),
    path('bookings/', views.booking_report, name='booking_report'),
    path('customers/', views.customer_report, name='customer_report'),
]
