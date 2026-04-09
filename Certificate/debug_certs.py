
import os
import django
from django.conf import settings

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'certchain.settings')
django.setup()

from certificates.models import Certificate
from blockchain.contract import BlockchainService
from blockchain.config import CONTRACT_ADDRESS

def check_certs():
    print(f"Contract Address: {CONTRACT_ADDRESS}")
    certs = Certificate.objects.all()
    if not certs:
        print("No certificates found in DB.")
        return

    bs = BlockchainService()
    print(f"Blockchain Connected: {bs.is_connected()}")

    for cert in certs:
        print(f"\n--- Certificate {cert.certificate_id} ---")
        print(f"Student: {cert.student.full_name}")
        print(f"DB Hash: {cert.certificate_hash}")
        print(f"DB TX:   {cert.blockchain_tx}")
        print(f"Revoked: {cert.is_revoked}")

        if not CONTRACT_ADDRESS:
            print("Skipping blockchain check (no contract address)")
            continue

        try:
            chain_data = bs.verify_certificate(CONTRACT_ADDRESS, str(cert.certificate_id))
            print(f"Chain Data: {chain_data}")
            
            if chain_data.get('valid'):
                chain_hash = chain_data['cert_hash']
                db_hash = cert.certificate_hash
                if chain_hash == db_hash:
                    print("✅ Hash MATCH")
                else:
                    print(f"❌ Hash MISMATCH! Chain: '{chain_hash}' vs DB: '{db_hash}'")
            else:
                print("❌ Invalid on Chain")
        except Exception as e:
            print(f"❌ Blockchain Error: {e}")

if __name__ == "__main__":
    check_certs()
