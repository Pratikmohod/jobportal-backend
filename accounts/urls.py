from django.urls import path
from .views import RegisterView, ProfileView,UserListView, AddConnectionView, RemoveConnectionView
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView
)

urlpatterns = [
    path('register/',RegisterView.as_view()),
    path('login/',TokenObtainPairView.as_view()),
    path('refresh/',TokenRefreshView.as_view()),
    path("profile/",ProfileView.as_view()),
    path("users/",UserListView.as_view()),
    path("connection/add/<int:pk>/",AddConnectionView.as_view()),
    path("connection/remove/<int:pk>/",RemoveConnectionView.as_view()),
]
