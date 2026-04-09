from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

class CustomUserAdmin(UserAdmin):
    model = User
    # Add 'institution' to the list display
    list_display = UserAdmin.list_display + ('institution',)
    
    # Add 'institution' to the fieldsets (Edit User page)
    fieldsets = UserAdmin.fieldsets + (
        ('Institution Info', {'fields': ('institution',)}),
    )
    
    # Add 'institution' to the add_fieldsets (Create User page)
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Institution Info', {'fields': ('institution',)}),
    )

admin.site.register(User, CustomUserAdmin)
