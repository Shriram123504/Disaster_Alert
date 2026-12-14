from django.contrib.auth import get_user_model
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from .forms import NotificationLoginForm
from .models import Notification


# Get Notification Account from separate session
def get_notification_user(request):

    user_id = request.session.get("notification_user_id")

    if not user_id:
        return None

    User = get_user_model()

    return User.objects.filter(
        id=user_id,
        is_active=True
    ).first()


# Notification Login
def notification_login(request):

    # Always display this login page on GET
    if request.method == "POST":

        form = NotificationLoginForm(
            request,
            data=request.POST
        )

        if form.is_valid():

            user = form.get_user()

            # Rotate session key without logging out main account
            request.session.cycle_key()

            # Store separate notification login
            request.session["notification_user_id"] = user.pk

            request.session.modified = True

            return redirect(
                "user_notifications:notification_list"
            )

    else:

        form = NotificationLoginForm(request)

    return render(
        request,
        "user_notifications/login.html",
        {"form": form}
    )


# User Notification Dashboard
def notification_list(request):

    user = get_notification_user(request)

    # Notification Login Required
    if user is None:
        return redirect("user_notifications:login")

    notifications = Notification.objects.filter(
        recipient=user
    ).order_by("-created_at")

    unread_count = notifications.filter(
        is_read=False
    ).count()

    return render(
        request,
        "user_notifications/notification_list.html",
        {
            "notifications": notifications,
            "unread_count": unread_count,
            "notification_user": user,
        }
    )


# Mark Notification as Read
@require_POST
def mark_as_read(request, notification_id):

    user = get_notification_user(request)

    if user is None:
        return redirect("user_notifications:login")

    notification = get_object_or_404(
        Notification,
        id=notification_id,
        recipient=user
    )

    notification.is_read = True

    notification.save(update_fields=["is_read"])

    return redirect(
        "user_notifications:notification_list"
    )


# Delete Single Notification
@require_POST
def delete_notification(request, notification_id):

    user = get_notification_user(request)

    if user is None:
        return redirect("user_notifications:login")

    notification = get_object_or_404(
        Notification,
        id=notification_id,
        recipient=user
    )

    notification.delete()

    return redirect(
        "user_notifications:notification_list"
    )


# Delete All Notifications for Notification User
@require_POST
def delete_all_notifications(request):

    user = get_notification_user(request)

    if user is None:
        return redirect("user_notifications:login")

    Notification.objects.filter(
        recipient=user
    ).delete()

    return redirect(
        "user_notifications:notification_list"
    )


# Notification Logout
@require_POST
def notification_logout(request):

    # Remove only Notification App session
    request.session.pop("notification_user_id", None)

    return redirect("user_notifications:login")