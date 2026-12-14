from django.urls import path, include
from . import views

urlpatterns = [
    # Authentication
    path('', views.Login, name='login'),
    path('logout/', views.Logout, name='logout'),
    path('register/', views.Register, name='register'),
    path('login_check/', views.Login_Check, name='login_check'),

    # Password Management
    path('forgot-password/', views.forgot_password, name='forgot_password'),
    path('reset-password/', views.reset_password, name='reset_password'),

    # Dashboard
    path('dashboard/', views.DashBoard, name='dashboard'),
    path('home/', views.Home, name='home'),

    # AI & Earth
    path('Chat_Ai/', views.Ai_Page, name='chatai'),
    path('Earth3D/', views.Earth_View, name='earth3D'),

    # Map & Location
    path('map-view/', views.map_view, name='map_view'),
    path('save-location/', views.save_location, name='save_location'),
    path('send-alert/', views.send_disaster_alert, name='send_disaster_alert'),
    path('disaster-history/',views.get_disaster_history,name='disaster_history'),


    # Weather
    path('api/user-weather/', views.user_weather, name='user_weather'),

    # User Pages
    path('profile/', views.user_profile, name='user_profile'),
    path('contact-us/', views.contact_us, name='contact_us'),
    path('help-support/', views.help_support, name='help_support'),
    path('emergency-contact/', views.emergency_contact, name='emergency_contact'),

    # Notifications
    path('notifications/', include('user_notifications.urls')),
]