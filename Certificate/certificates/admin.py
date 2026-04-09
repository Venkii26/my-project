from django.contrib import admin
from .models import Certificate

@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ('certificate_id', 'student', 'institution', 'issued_at', 'is_revoked')
    search_fields = ('certificate_id', 'student__full_name', 'institution__name')
    list_filter = ('is_revoked', 'issued_at', 'institution')
    readonly_fields = ('certificate_id', 'certificate_hash', 'blockchain_tx', 'issued_at')
