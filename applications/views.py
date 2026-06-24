from django.shortcuts import render
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import ValidationError
from notifications.models import Notification
from .models import Application
from .serializers import ApplicationSerializer
from rest_framework.response import Response
# Create your views here.

class ApplyJobView(generics.CreateAPIView):
    serializer_class= ApplicationSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):


        if self.request.user.role != "jobseeker":
            raise ValidationError(
              {"message": "Only job seekers can apply for jobs."}  
            )
        
        if not self.request.user.resume:
            raise ValidationError({
                "message": "Please upload your resume before applying."
            })
        
        job = serializer.validated_data['job']

        already_applied = Application.objects.filter(
            applicant=self.request.user,
            job=job
        ).exists()

        if already_applied:
            raise ValidationError(
                {"message": "You have already applied for this job."}
            )
        
        
        
        application = serializer.save(
            applicant = self.request.user
        )

        # Recruiter notification
        Notification.objects.create(
            user=job.user,
            message=f"{self.request.user.username} applied for {job.title}"
        )

        # Applicant notification
        Notification.objects.create(
            user=self.request.user,
            message=f"You successfully applied for {job.title}"
        )
        

class MyApplicationView(generics.ListAPIView):
    serializer_class= ApplicationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Application.objects.filter(
            applicant = self.request.user
        )    
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["request"] = self.request
        return context


class RecruiterApplicationsView(generics.ListAPIView):
    serializer_class = ApplicationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if self.request.user.role != "hiring":
            raise ValidationError(
                {"message": "Only recruiters can view applications."}
            )
        return Application.objects.filter(
            job__user= self.request.user
        )
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["request"] = self.request
        return context

class UpdateApplicationStatusView(generics.UpdateAPIView):
    serializer_class = ApplicationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if self.request.user.role != "hiring":
            raise ValidationError(
                {"message": "Only recruiters can update application status."}
            )

        return Application.objects.filter(
            job__user=self.request.user
        )
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["request"] = self.request
        return context

    def patch(self, request, *args, **kwargs):

        application = self.get_object()

        new_status = request.data.get("status")
        
        old_status = application.status

        if new_status not in ["accepted", "rejected", "pending"]:
            raise ValidationError({
                "message": "Invalid status"
            })

        application.status = new_status
        application.save()

        # Create notification only when status changes
        if old_status != new_status:

            if new_status == "accepted":
                Notification.objects.create(
                    user=application.applicant,
                    message=f"Your application for {application.job.title} was accepted."
                )

            elif new_status == "rejected":
                Notification.objects.create(
                    user=application.applicant,
                    message=f"Your application for {application.job.title} was rejected."
                )

        serializer = self.get_serializer(application)

        return Response(serializer.data)