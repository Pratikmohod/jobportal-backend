from rest_framework import serializers
from .models import Application


class ApplicationSerializer(serializers.ModelSerializer):
    applicant_name = serializers.CharField(
        source = 'applicant.username',
        read_only =True

    )
    applicant_email = serializers.CharField(
        source='applicant.email',
        read_only=True
    )

    
    applicant_mobile = serializers.CharField(
        source='applicant.mobile_no',
        read_only=True
    )
    applicant_role = serializers.CharField(
        source='applicant.role',
        read_only=True
    )

    skills = serializers.CharField(
        source="applicant.skills",
        read_only=True
    )


    job_title = serializers.CharField(
        source = 'job.title',
        read_only =True

    )
    company_name = serializers.CharField(
        source = 'job.company_name',
        read_only =True

    )

    resume_url = serializers.SerializerMethodField()

    class Meta:
        model = Application
        fields = "__all__"

        read_only_fields = [
            'applicant',
            'applied_at',
        ]

    def get_resume_url(self, obj):

        request = self.context.get("request")

        if obj.applicant.resume and request:
            return request.build_absolute_uri(
                obj.applicant.resume.url
            )

        return None