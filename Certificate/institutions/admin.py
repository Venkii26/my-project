from django.contrib import admin
from .models import Institution

@admin.register(Institution)
class InstitutionAdmin(admin.ModelAdmin):
    list_display = ('name', 'wallet_address', 'is_active', 'created_at')
    search_fields = ('name', 'wallet_address')
    list_filter = ('is_active', 'created_at')
