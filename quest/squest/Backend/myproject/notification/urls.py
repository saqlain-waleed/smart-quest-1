from django.urls import path
from .views import get_user_notifications,delete_notification

urlpatterns = [
    path('notifications/<int:user_id>/', get_user_notifications, name='user_notifications'),
    path("notifications/delete/<int:user_id>/", delete_notification, name="delete-notification"),
]
