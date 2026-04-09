from django.db import models
from django.conf import settings

class Student(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True, related_name='student_profile')
    institution = models.ForeignKey('institutions.Institution', on_delete=models.CASCADE, related_name='students')
    full_name = models.CharField(max_length=255)
    register_number = models.CharField(max_length=50, blank=True, null=True)
    department = models.CharField(max_length=100, blank=True, null=True)
    email = models.EmailField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('institution', 'register_number')

    def __str__(self):
        return f"{self.full_name} ({self.register_number}) - {self.institution.name}"
