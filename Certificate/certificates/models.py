import uuid
from django.db import models

class Certificate(models.Model):
    certificate_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    student = models.ForeignKey('students.Student', on_delete=models.CASCADE, related_name='certificates')
    institution = models.ForeignKey('institutions.Institution', on_delete=models.CASCADE, related_name='issued_certificates')
    certificate_file = models.FileField(upload_to='certificates/')
    certificate_hash = models.CharField(max_length=66) # 0x + 64 hex chars
    blockchain_tx = models.CharField(max_length=66, blank=True, null=True)
    is_revoked = models.BooleanField(default=False)
    issued_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return str(self.certificate_id)
