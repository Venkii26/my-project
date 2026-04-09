from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static

from verification import views as verify_views
from accounts import views as account_views
from institutions import views as institution_views
from certificates import views as cert_views
from students import views as student_views

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Public Verification
    path('', verify_views.index, name='index'),
    path('verify/', verify_views.verify_page, name='verify_page'),
    path('verify/<str:certificate_id>/', verify_views.verify_certificate, name='verify_certificate'),
    
    # Auth
    path('login/', account_views.login_view, name='login'),
    path('logout/', account_views.logout_view, name='logout'),
    
    # Institution Dashboard
    path('dashboard/', institution_views.dashboard, name='dashboard'),
    path('dashboard/add-student/', institution_views.add_student, name='add_student'),
    
    # Student Dashboard
    path('student/dashboard/', student_views.student_dashboard, name='student_dashboard'),

    # Certificate Management
    path('certificates/issue/', cert_views.issue_certificate, name='issue_certificate'),
    path('certificates/revoke/<uuid:cert_id>/', cert_views.revoke_certificate, name='revoke_certificate'),
    
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
