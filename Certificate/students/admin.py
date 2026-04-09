from django.contrib import admin
from .models import Student

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'register_number', 'department', 'email', 'institution', 'created_at')
    search_fields = ('full_name', 'register_number', 'email')
    list_filter = ('institution', 'department', 'created_at')
