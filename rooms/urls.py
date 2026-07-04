
from django.urls import path
from . import views

app_name = 'rooms'

urlpatterns = [
    
    path('', views.room_list, name='room_list'),
    path('<int:pk>/', views.room_detail, name='room_detail'),
    
    
    path('create/', views.room_create, name='room_create'),
    path('<int:pk>/edit/', views.room_edit, name='room_edit'),
    path('<int:pk>/delete/', views.room_delete, name='room_delete'),
    
    
    path('<int:pk>/update_status/', views.room_status_update, name='room_status_update'),
    
    
    path('check-availability/', views.check_availability, name='check_availability'),
]