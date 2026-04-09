from django.db import models
from eth_account import Account
import secrets

class Institution(models.Model):
    name = models.CharField(max_length=255)
    wallet_address = models.CharField(max_length=42, unique=True, blank=True)
    private_key = models.CharField(max_length=255, blank=True) # In production, encrypt this!
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.wallet_address or not self.private_key:
            # Generate a secure private key
            priv = secrets.token_hex(32)
            private_key = "0x" + priv
            account = Account.from_key(private_key)
            
            self.private_key = private_key
            self.wallet_address = account.address
            
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name
