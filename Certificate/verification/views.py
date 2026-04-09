from django.shortcuts import render, get_object_or_404, redirect
from certificates.models import Certificate
from blockchain.contract import BlockchainService
from blockchain.config import CONTRACT_ADDRESS
import qrcode
import io
import base64

def index(request):
    if request.method == 'POST':
        cert_id = request.POST.get('certificate_id')
        if cert_id:
            return redirect('verify_certificate', certificate_id=cert_id.strip())
    return render(request, 'verification/index.html')

def verify_certificate(request, certificate_id):
    # This view is for the URL /verify/<str>
    context = {}
    certificate_id = certificate_id.strip()
    try:
        # Try to find by UUID first
        try:
            cert = Certificate.objects.get(certificate_id=certificate_id)
        except (Certificate.DoesNotExist, ValueError):
             # If not UUID or not found, try by transaction hash
             try:
                 cert = Certificate.objects.get(blockchain_tx=certificate_id)
             except Certificate.DoesNotExist:
                 # Try by Certificate Hash
                 try:
                     cert = Certificate.objects.get(certificate_hash=certificate_id)
                 except Certificate.DoesNotExist:
                     context['error'] = "Certificate not found."
                     return render(request, 'verification/result.html', context)
        
        # Verify with Blockchain
        bs = BlockchainService()
        if not CONTRACT_ADDRESS:
             context['error'] = "System Error: Blockchain contract not configured."
        else:
            chain_data = bs.verify_certificate(CONTRACT_ADDRESS, str(cert.certificate_id))
            
            if chain_data.get('valid'):
                is_hash_match = (chain_data['cert_hash'] == cert.certificate_hash)
                is_revoked_chain = chain_data['is_revoked']
                
                context['valid'] = is_hash_match and not is_revoked_chain
                context['revoked'] = is_revoked_chain
                context['hash_match'] = is_hash_match
                context['chain_data'] = chain_data
                context['certificate'] = cert
                
                # Generate QR Code
                qr = qrcode.QRCode(
                    version=1,
                    error_correction=qrcode.constants.ERROR_CORRECT_L,
                    box_size=10,
                    border=4,
                )
                verify_url = request.build_absolute_uri(f'/verify/{cert.certificate_id}/')
                qr.add_data(verify_url)
                qr.make(fit=True)
                
                img = qr.make_image(fill_color="black", back_color="white")
                buffer = io.BytesIO()
                img.save(buffer, format="PNG")
                qr_base64 = base64.b64encode(buffer.getvalue()).decode()
                context['qr_code'] = qr_base64
                context['verify_url'] = verify_url
            else:
                 context['error'] = "Certificate not found on blockchain."
                 
    except Exception as e:
        context['error'] = f"Verification Failed: {str(e)}"
        
    return render(request, 'verification/result.html', context)

def verify_page(request):
    # This view is for the search box page
    if request.method == 'POST':
        cert_id = request.POST.get('certificate_id')
        if cert_id:
            return redirect('verify_certificate', certificate_id=cert_id)
    return render(request, 'verification/index.html')
