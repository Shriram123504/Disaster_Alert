from django.urls import path
from . import views

app_name = "user_notifications"

urlpatterns = [
    path("login/", views.notification_login, name="login"),
    path("logout/", views.notification_logout, name="logout"),
    path("", views.notification_list, name="notification_list"),
    path("<int:notification_id>/read/", views.mark_as_read, name="mark_as_read"),
    path("<int:notification_id>/delete/", views.delete_notification, name="delete_notification"),
    path("delete-all/", views.delete_all_notifications, name="delete_all_notifications"),
]