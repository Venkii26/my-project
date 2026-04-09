from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from certificates.models import Certificate

@login_required
def student_dashboard(request):
    # Ensure user is a student
    if not hasattr(request.user, 'student_profile'):
        return redirect('dashboard') # Redirect to institution dashboard if not a student
    
    student = request.user.student_profile
    certificates = Certificate.objects.filter(student=student).order_by('-issued_at')
    
    context = {
        'student': student,
        'certificates': certificates
    }
    return render(request, 'students/dashboard.html', context)
