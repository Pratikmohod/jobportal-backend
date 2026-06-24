from django.db import models
from django.conf import settings

# Create your models here.

class Job(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="jobs"
        )
    title = models.CharField(max_length=200)
    description = models.TextField()
    experience = models.CharField(max_length=100)
    skills = models.CharField(max_length=500)
    company_name = models.CharField(max_length=200)
    salary = models.CharField(max_length=100)
    location = models.CharField(max_length=200)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
