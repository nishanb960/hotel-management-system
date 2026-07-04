# dashboard/urls.py
from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('redirect/', views.dashboard_redirect, name='redirect'),
    path('admin/', views.admin_dashboard, name='admin_dashboard'),
    path('reception/', views.reception_dashboard, name='reception_dashboard'),
    path('customer/', views.customer_dashboard, name='customer_dashboard'),
    path('staff/', views.staff_dashboard, name='staff_dashboard'),  
]