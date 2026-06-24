from django.urls import path
from .views import NotificationListView, mark_notifications_read

urlpatterns = [
    path("mynotification/",NotificationListView.as_view()),
    path("mark-read/",mark_notifications_read,),
]