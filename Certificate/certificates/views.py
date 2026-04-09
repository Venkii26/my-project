from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Certificate
from students.models import Student
from .services.hashing import hash_file
from blockchain.contract import BlockchainService
from blockchain.config import CONTRACT_ADDRESS
from institutions.models import Institution

@login_required
def issue_certificate(request):
    if not request.user.institution:
        messages.error(request, "You are not an institution admin.")
        return redirect('index')

    if request.method == 'POST':
        student_id = request.POST.get('student')
        cert_file = request.FILES.get('certificate_file')
        
        if not student_id or not cert_file:
            messages.error(request, "Please provide all fields.")
            return redirect('issue_certificate')

        student = get_object_or_404(Student, id=student_id)
        
        # Check if user belongs to the same institution
        if request.user.institution != student.institution:
             messages.error(request, "You can only issue certificates for your institution.")
             return redirect('dashboard')

        # Hash file
        file_hash = hash_file(cert_file)
        
        # Create DB record
        cert = Certificate.objects.create(
            student=student,
            institution=request.user.institution,
            certificate_file=cert_file,
            certificate_hash=file_hash
        )
        
        # Blockchain Interaction
        try:
            bs = BlockchainService()
            inst = request.user.institution
            
            # Auto-fund for Ganache dev environment
            bs.fund_account_if_needed(inst.wallet_address)
            
            if not CONTRACT_ADDRESS:
                 raise Exception("Contract address not configured in blockchain/config.py or .env")

            tx_hash = bs.issue_certificate(
                CONTRACT_ADDRESS,
                inst.wallet_address,
                inst.private_key,
                str(cert.certificate_id),
                file_hash
            )
            
            cert.blockchain_tx = tx_hash
            cert.save()
            messages.success(request, f"Certificate issued successfully! TX: {tx_hash}")
            return redirect('dashboard')
        except Exception as e:
            cert.delete() # Cleanup on failure
            messages.error(request, f"Blockchain Error: {e}")
            return redirect('issue_certificate')
    
    # GET: Show form
    students = Student.objects.filter(institution=request.user.institution)
    return render(request, 'certificates/issue.html', {'students': students})

@login_required
def revoke_certificate(request, cert_id):
    cert = get_object_or_404(Certificate, certificate_id=cert_id)
    if request.user.institution != cert.institution:
        messages.error(request, "Unauthorized.")
        return redirect('dashboard')
        
    try:
        bs = BlockchainService()
        inst = request.user.institution
        
        # Auto-fund for Ganache dev environment
        bs.fund_account_if_needed(inst.wallet_address)
        
        if not CONTRACT_ADDRESS:
             raise Exception("Contract address not configured.")

        tx_hash = bs.revoke_certificate(
            CONTRACT_ADDRESS,
            inst.wallet_address,
            inst.private_key,
            str(cert.certificate_id)
        )
        cert.is_revoked = True
        cert.save()
        messages.success(request, f"Certificate revoked. TX: {tx_hash}")
    except Exception as e:
        messages.error(request, f"Error: {e}")
        
    return redirect('dashboard')
