from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from certificates.models import Certificate
from students.models import Student
from django.contrib.auth import get_user_model
from django.utils.crypto import get_random_string
from django.core.mail import send_mail
from django.conf import settings

User = get_user_model()

@login_required
def dashboard(request):
    if not request.user.institution:
        return render(request, 'institutions/no_institution.html')
    
    recent_certs = Certificate.objects.filter(institution=request.user.institution).order_by('-issued_at')[:10]
    total_certs = Certificate.objects.filter(institution=request.user.institution).count()
    total_students = Student.objects.filter(institution=request.user.institution).count()
    
    context = {
        'recent_certs': recent_certs,
        'total_certs': total_certs,
        'total_students': total_students,
        'institution': request.user.institution
    }
    return render(request, 'institutions/dashboard.html', context)

@login_required
def add_student(request):
    if not request.user.institution:
        return redirect('dashboard')
        
    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        register_number = request.POST.get('register_number')
        department = request.POST.get('department')
        
        if full_name and email:
            # Check for existing student with same email
            if Student.objects.filter(email=email, institution=request.user.institution).exists():
                messages.error(request, f"Student with email {email} already exists.")
            # Check for existing student with same register number (if provided)
            elif register_number and Student.objects.filter(register_number=register_number, institution=request.user.institution).exists():
                messages.error(request, f"Student with register number {register_number} already exists.")
            else:
                # Create Student
                student = Student.objects.create(
                    institution=request.user.institution,
                    full_name=full_name,
                    email=email,
                    register_number=register_number,
                    department=department
                )
                
                # Create User Account for Student
                user_exists = User.objects.filter(username=email).exists()
                if not user_exists:
                    try:
                        # Generate random secure password
                        password = get_random_string(length=10)
                        user = User.objects.create_user(username=email, email=email, password=password)
                        student.user = user
                        student.save()
                        
                        # Send Email
                        try:
                            subject = f'Welcome to CertChain - Your Login Credentials'
                            message = f"""
Hello {full_name},

You have been registered on the CertChain Platform by {request.user.institution.name}.

Here are your login details:
Username: {email}
Password: {password}

Please login at {request.build_absolute_uri('/login/')} to view your certificates.

Best regards,
CertChain Team
                            """
                            send_mail(
                                subject,
                                message,
                                settings.DEFAULT_FROM_EMAIL,
                                [email],
                                fail_silently=False,
                            )
                            messages.success(request, f"Student added & Email sent! Password: {password}")
                        except Exception as mail_err:
                            messages.warning(request, f"Student added! Password: {password}. BUT Email failed: {mail_err}")

                    except Exception as e:
                        messages.warning(request, f"Student added but failed to create login account: {e}")
                else:
                    messages.info(request, f"Student added. User account {email} already exists.")

                return redirect('dashboard')
        else:
            messages.error(request, "Please provide at least Full Name and Email.")
            
    return render(request, 'institutions/add_student.html')
