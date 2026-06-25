from django.db import models
from django.contrib.auth.models import AbstractUser
from cloudinary_storage.storage import RawMediaCloudinaryStorage
# Create your models here.

class User(AbstractUser):
    ROLE_CHOICES = (
        ("jobseeker","Job Seeker"),
        ("hiring","Hiring"),
    )

    GENDER_CHOICE = (
        ("male","Male"),
        ("female","Female"),
        ("other","Other"),
    )

    mobile_no = models.CharField(max_length=15,blank=True,null=True)
    gender = models.CharField(max_length=10,choices=GENDER_CHOICE)
    role = models.CharField(max_length=20,choices=ROLE_CHOICES)
    skills = models.TextField(blank=True,null=True,help_text="Comma seperated skills")
    resume = models.FileField(
        storage=RawMediaCloudinaryStorage(),
        upload_to="resumes/",
        blank=True,
        null=True
    )
    dob = models.DateField(null=True,blank=True)
    
    connections = models.ManyToManyField(
        "self",
        blank=True,
        symmetrical=False,
    )

    def __str__(self):
        return self.username



