from rest_framework import serializers
from .models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError


class RegisterSerializer(serializers.ModelSerializer):

    confirmPassword = serializers.CharField(write_only=True)

    class Meta:
        model = User

        fields = [
            "username",
            "email",
            "password",
            "confirmPassword",
            "mobile_no",
            "gender",
            "role",
            "skills",
            "resume",
            "dob",
            
        ]

        extra_kwargs = {
            "password": {
                "write_only": True
            }
        }

    def validate(self, data):

        # Password match validation
        if data['password'] != data['confirmPassword']:
            raise serializers.ValidationError({
                "password": "Passwords do not match."
            })

        # Username already exists
        if User.objects.filter(username=data['username']).exists():
            raise serializers.ValidationError({
                "username": "Username already exists."
            })

        # Email already exists
        if User.objects.filter(email=data['email']).exists():
            raise serializers.ValidationError({
                "email": "Email already exists."
            })

        # Strong password validation
        try:
            validate_password(data['password'])

        except ValidationError as e:
            raise serializers.ValidationError({
                "password": list(e.messages)
            })

        return data

    def create(self, validated_data):

        # Remove confirmPassword field
        validated_data.pop('confirmPassword')

        # Extract password
        password = validated_data.pop('password')

        # Create user
        user = User.objects.create(**validated_data)

        # Hash password
        user.set_password(password)
        user.save()

        return user
    
    def validate_resume(self, value):

        if value:
            allowed = [".pdf", ".doc", ".docx"]

            import os
            extension = os.path.splitext(value.name)[1].lower()

            if extension not in allowed:
                raise serializers.ValidationError(
                    "Only PDF, DOC and DOCX files are allowed."
                )
        return value
            

class ProfileSerializer(serializers.ModelSerializer):
    mutual_connections = serializers.SerializerMethodField()
    resume_url = serializers.SerializerMethodField()
    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "mobile_no",
            "gender",
            "role",
            "skills",
            "resume",
            "resume_url",
            "dob",
            "connections",
            "mutual_connections",
        ]    
    
    def get_mutual_connections(self, obj):
        request = self.context.get("request")

        if not request:
            return 0

        current_user = request.user

        mutual = (
            current_user.connections.all()
            .intersection(obj.connections.all())
        )

        return len(mutual)
    
    def get_resume_url(self, obj):
        request = self.context.get("request")

        if obj.resume and request:
            return request.build_absolute_uri(
                obj.resume.url
            )
        return None