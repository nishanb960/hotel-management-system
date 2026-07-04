from django.urls import path
from . import views

app_name = 'payments'


urlpatterns = [
    path('', views.payment_list, name='payment_list'),
    path('select-booking/', views.select_booking_for_payment, name='select_booking'),
    path('create/<int:booking_id>/', views.create_payment, name='create_payment'),
    path('<int:pk>/', views.payment_detail, name='payment_detail'),  
    path('<int:pk>/edit/', views.payment_edit, name='payment_edit'),
    path('<int:pk>/receipt/', views.generate_receipt, name='generate_receipt'),
    path('esewa/<int:booking_id>/', views.esewa_payment, name='esewa_payment'),
    path('esewa/success/', views.esewa_success, name='esewa_success'),
    path('esewa/failure/', views.esewa_failure, name='esewa_failure'),
    path('export/', views.export_payments, name='export_payments'),
    
]