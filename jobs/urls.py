from django.urls import path
from .views import JobListCreateView, JobDetailsView

urlpatterns = [
    path("", JobListCreateView.as_view()),
    path("<int:pk>/", JobDetailsView.as_view()),
]