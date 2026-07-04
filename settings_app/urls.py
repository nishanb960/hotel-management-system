
from django.urls import path
from . import views

app_name = 'settings'

urlpatterns = [
    path('', views.settings_dashboard, name='settings'),
    path('profile/', views.profile_settings, name='profile'),
    path('security/', views.security_settings, name='security'),
    path('notifications/', views.notification_settings, name='notifications'),
    path('general/', views.general_settings, name='general'),
    path('update-profile/', views.update_profile, name='update_profile'),
    path('change-password/', views.change_password, name='change_password'),
]