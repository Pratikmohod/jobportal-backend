from django.urls import path
from .views import *

urlpatterns = [
    path('apply/', ApplyJobView.as_view()),
    path('my-application/', MyApplicationView.as_view()),
    path('received-applications/', RecruiterApplicationsView.as_view()),
    path('update-status/<int:pk>/', UpdateApplicationStatusView.as_view()),
]