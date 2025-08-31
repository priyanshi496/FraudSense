from django.urls import path
from django.contrib import admin
from fraud_model import views as fm

urlpatterns = [
    
    path('admin/', admin.site.urls),
    path('', fm.home_view, name='home'),
    path('about/', fm.about_view, name='about'),
    path('signup/', fm.signup_view, name='signup'),
    path('login/', fm.login_view, name='login'),
    path('logout/', fm.logout_view, name='logout'),
    path('customer/check/', fm.customer_fraud_check_view, name='customer_check'),
    path('customer/confirm-fraud/', fm.confirm_fraud_view, name='confirm_fraud'),
    
    path('employee/dashboard/', fm.employee_dashboard_view, name='employee_dashboard'),
    path('employee/fraud-reports/', fm.view_fraud_reports_view, name='view_fraud_reports'),
    path('employee/submission/<int:submission_id>/',fm.customer_submission_detail_view, name='customer_submission_detail'),
    path('employee//submission_overview/', fm.submission_view, name='submission_overview'),
    path('employee/', fm.employee_home_view, name='employee_home'),
    path('employee/reverify/<int:submission_id>/', fm.employee_reverify_view, name='employee_reverify'),
    path('employee/result/<int:is_fraud>/', fm.employee_verification_result_view, name='employee_verification_result'),
    path('model-insights/', fm.model_insights_view, name='model_insights'),
    path("fraud-websites/", fm.fraud_websites_view, name="fraud_websites"),
]