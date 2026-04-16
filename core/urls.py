from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('emp/',views.emp,name='emp'),
      path('att/',views.att,name='att'),
        path('lea/',views.lea,name='lea'),

    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('hr-dashboard/', views.hr_dashboard, name='hr_dashboard'),
    path('employee-dashboard/', views.employee_dashboard, name='employee_dashboard'),

    path('add-employee/', views.add_employee, name='add_employee'),
    path('employees/', views.employee_list, name='employee_list'),
    path('edit-employee/<int:id>/', views.edit_employee, name='edit_employee'),
    path('delete-employee/<int:id>/', views.delete_employee, name='delete_employee'),

    # path('check-in/', views.check_in, name='check_in'),
    # path('check-out/', views.check_out, name='check_out'),
    # path('attendance/', views.attendance_list, name='attendance_list'),

    path('apply-leave/', views.apply_leave, name='apply_leave'),
    path('my-leaves/', views.my_leaves, name='my_leaves'),
    path('leave-requests/', views.leave_requests, name='leave_requests'),
    path('approve-leave/<int:id>/', views.approve_leave, name='approve_leave'),
    path('reject-leave/<int:id>/', views.reject_leave, name='reject_leave'),

    # ✅ FIXED HERE
    path('upload-document/', views.upload_document, name='upload_document'),
    path('approve-doc/<int:doc_id>/', views.approve_document, name='approve_doc'),
    path('reject-doc/<int:doc_id>/', views.reject_document, name='reject_doc'),

    path('admin-documents/', views.admin_documents, name='admin_documents'),

    path('add-payroll/', views.add_payroll, name='add_payroll'),

    path('add-payroll/', views.add_payroll, name='add_payroll'),
    path('my-salary/', views.my_salary, name='my_salary'), 


#     path('attendance/', views.attendance_page, name='attendance'),
# path('check-in/', views.check_in, name='check_in'),
# path('check-out/', views.check_out, name='check_out'),




    # Employee
    path('attendance/', views.attendance_page, name='attendance'),
    path('check-in/', views.check_in, name='check_in'),
    path('check-out/', views.check_out, name='check_out'),

    # Admin
    path('admin-attendance/', views.admin_attendance, name='admin_attendance'),


path('documents/', views.documents_page, name='documents'),

path('employee/profile/', views.employee_profile, name='employee_profile'),

path('employee/profile/', views.employee_profile, name='employee_profile'),
path('notifications/', views.notifications, name='notifications'),
path('my-payslips/', views.employee_payslips, name='employee_payslips'),
path('generate-payslip/<int:emp_id>/', views.generate_payslip, name='generate_payslip'),
path('admin-payslips/', views.admin_payslips, name='admin_payslips'),
path('download-payslip/<int:payslip_id>/', views.download_payslip, name='download_payslip'),


]