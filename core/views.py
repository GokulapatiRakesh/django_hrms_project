from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils import timezone

from accounts.models import User
from .models import Employee, Attendance, Leave, Document, Payroll


# =======================
# HOME
# =======================
def home(request):
    return render(request, 'home.html')

def emp(request):
    return render(request,"emp.html")
def att(request):
    return render(request,"att.html")
def lea(request):
    return render(request,"lea.html")


# =======================
# DASHBOARDS
# =======================

@login_required
def admin_dashboard(request):
    if request.user.role != 'admin':
        return redirect('home')

    # Existing data
    total_employees = Employee.objects.count()
    today = timezone.now().date()
    today_attendance = Attendance.objects.filter(date=today).count()
    documents = Document.objects.all()

    # ✅ Notification count
    unread_count = Notification.objects.filter(
        user=request.user,
        is_read=False
    ).count()

    return render(request, 'admin_dashboard.html', {
        'total_employees': total_employees,
        'today_attendance': today_attendance,
        'documents': documents,
        'unread_count': unread_count,   # ✅ added
    })

@login_required
def hr_dashboard(request):
    if request.user.role != 'hr':
        return redirect('home')

    return render(request, 'hr_dashboard.html')


from django.utils import timezone

from django.contrib.auth.decorators import login_required
from django.utils import timezone

@login_required
def employee_dashboard(request):
    emp = Employee.objects.filter(user=request.user).first()
    today = timezone.now().date()

    # ✅ Attendance
    today_attendance = Attendance.objects.filter(
        employee=emp,
        date=today
    ).first()

    # ✅ Leaves
    leaves = Leave.objects.filter(employee=emp)
    total_leaves = leaves.count()
    pending_leaves = leaves.filter(status='Pending').count()

    # ✅ Salary
    latest_salary = Payroll.objects.filter(
        user=request.user
    ).order_by('-month').first()

    # ✅ Documents
    documents = Document.objects.filter(user=request.user)
    total_docs = documents.count()
    pending_docs = documents.filter(status='Pending').count()

    # ✅ Notifications (FIXED)
    unread_count = Notification.objects.filter(
        user=request.user,
        is_read=False
    ).count()

    # ✅ FINAL CONTEXT
    context = {
        'today_attendance': today_attendance,
        'total_leaves': total_leaves,
        'pending_leaves': pending_leaves,
        'latest_salary': latest_salary,
        'total_docs': total_docs,
        'pending_docs': pending_docs,
        'unread_count': unread_count,   # ✅ use this in template
    }

    return render(request, 'employee_dashboard.html', context)
# =======================
# EMPLOYEE CRUD
# =======================

def add_employee(request):
    if request.method == "POST":
        user_id = request.POST.get("user")

        Employee.objects.create(
            user_id=user_id,
            department=request.POST.get("department"),
            designation=request.POST.get("designation"),
            phone=request.POST.get("phone"),
            emp_id=request.POST.get("emp_id"),
            date_of_joining=request.POST.get("doj"),
            gender=request.POST.get("gender"),
        )

        return redirect('employee_list')

    users = User.objects.all()
    return render(request, 'add_employee.html', {'users': users})

@login_required
def employee_list(request):
   
    if request.user.role not in ['admin', 'hr']:
        return redirect('home')

    employees = Employee.objects.all()
    return render(request, 'employee_list.html', {'employees': employees})


@login_required
def edit_employee(request, id):
    if request.user.role not in ['admin', 'hr']:
        return redirect('home')

    emp = get_object_or_404(Employee, id=id)

    if request.method == 'POST':
        # ✅ FULL ACCESS (Admin/HR)
        emp.emp_id = request.POST.get('emp_id')
        emp.department = request.POST.get('department')
        emp.designation = request.POST.get('designation')
        emp.phone = request.POST.get('phone')
        emp.date_of_joining = request.POST.get('date_of_joining')
        emp.gender = request.POST.get('gender')

        emp.razorpay_contact = request.POST.get('razorpay_contact')
        emp.razorpay_fund_account = request.POST.get('razorpay_fund_account')

        if request.FILES.get('profile_pic'):
            emp.profile_pic = request.FILES.get('profile_pic')

        emp.save()

        return redirect('employee_list')

    return render(request, 'edit_employee.html', {'emp': emp})

@login_required
def delete_employee(request, id):
    if request.user.role not in ['admin', 'hr']:
        return redirect('home')

    emp = get_object_or_404(Employee, id=id)
    emp.user.delete()

    return redirect('employee_list')



# =======================
# LEAVE MANAGEMENT
# =======================

from .models import Notification

@login_required
def apply_leave(request):
    if request.user.role != 'employee':
        return redirect('home')

    emp = Employee.objects.get(user=request.user)

    if request.method == 'POST':
        Leave.objects.create(
            employee=emp,
            leave_type=request.POST['leave_type'],
            start_date=request.POST['start_date'],
            end_date=request.POST['end_date'],
            reason=request.POST['reason']
        )

        # 🔥 SEND NOTIFICATION TO ADMIN
        admins = User.objects.filter(role='admin')

        for admin in admins:
            Notification.objects.create(
                user=admin,
                message=f"{request.user.username} applied for leave"
            )

        return redirect('my_leaves')

    return render(request, 'apply_leave.html')

@login_required
def my_leaves(request):
    if request.user.role != 'employee':
        return redirect('home')

    emp = Employee.objects.get(user=request.user)
    leaves = Leave.objects.filter(employee=emp).order_by('-id')

    # Add days dynamically
    for leave in leaves:
        leave.total_days = (leave.end_date - leave.start_date).days + 1

    return render(request, 'my_leaves.html', {
        'leaves': leaves
    })

@login_required
def leave_requests(request):
    if request.user.role not in ['admin', 'hr']:
        return redirect('home')

    leaves = Leave.objects.all().order_by('-id')
    return render(request, 'leave_requests.html', {'leaves': leaves})


@login_required
def approve_leave(request, id):
    leave = get_object_or_404(Leave, id=id)
    leave.status = 'Approved'
    leave.save()
    return redirect('leave_requests')


@login_required
def reject_leave(request, id):
    leave = get_object_or_404(Leave, id=id)
    leave.status = 'Rejected'
    leave.save()
    return redirect('leave_requests')


# =======================
# DOCUMENTS
# =======================

def upload_document(request):
    if request.method == 'POST':
        Document.objects.create(
            user=request.user,
            file=request.FILES['file'],
            document_type=request.POST['document_type']
        )
        return redirect('employee_dashboard')

    return render(request, 'upload_document.html')

@login_required
def documents_page(request):
    try:
        emp = Employee.objects.get(user=request.user)
    except Employee.DoesNotExist:
        return redirect('home')

    documents = Document.objects.filter(user=request.user)

    return render(request, 'documents.html', {
        'documents': documents
    })

def admin_documents(request):
    documents = Document.objects.all()
    return render(request, 'admin_documents.html', {'documents': documents})


def approve_document(request, doc_id):
    doc = Document.objects.get(id=doc_id)
    doc.status = 'Approved'
    doc.save()
    return redirect('admin_documents')


def reject_document(request, doc_id):
    doc = Document.objects.get(id=doc_id)
    doc.status = 'Rejected'
    doc.save()
    return redirect('admin_documents')


# =======================
# PAYROLL
# =======================

def add_payroll(request):
    if request.method == 'POST':
        Payroll.objects.create(
            user_id=request.POST['user'],
            salary=request.POST['salary'],
            bonus=request.POST['bonus'],
            deductions=request.POST['deductions'],
            month=request.POST['month']
        )
        return redirect('admin_dashboard')

    users = User.objects.filter(role='employee')  # ✅ FIXED
    return render(request, 'add_payroll.html', {'users': users})


def my_salary(request):
    payrolls = Payroll.objects.filter(user=request.user).order_by('-month')

    return render(request, 'my_salary.html', {
        'payrolls': payrolls
    })




from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.shortcuts import render, redirect
from .models import Employee, Attendance


# =======================
# EMPLOYEE ATTENDANCE PAGE
# =======================
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.shortcuts import render, redirect
from .models import Employee, Attendance


@login_required
def attendance_page(request):
    emp = Employee.objects.filter(user=request.user).first()

    today = timezone.now().date()

    today_attendance = None
    attendance_history = []

    if emp:
        # Today's attendance
        today_attendance = Attendance.objects.filter(
            employee=emp,
            date=today
        ).first()

        # Full history
        attendance_history = Attendance.objects.filter(
            employee=emp
        ).order_by('-date')

    return render(request, 'attendance.html', {
        'today_attendance': today_attendance,
        'attendance_history': attendance_history
    })

# =======================
# CHECK IN
# =======================
@login_required
def check_in(request):
    emp = Employee.objects.filter(user=request.user).first()

    if not emp:
        return redirect('employee_dashboard')

    today = timezone.now().date()

    attendance, created = Attendance.objects.get_or_create(
        employee=emp,
        date=today
    )

    if not attendance.check_in:
        attendance.check_in = timezone.now()
        attendance.save()

    return redirect('attendance')


# =======================
# CHECK OUT
# =======================
@login_required
def check_out(request):
    emp = Employee.objects.filter(user=request.user).first()

    if not emp:
        return redirect('employee_dashboard')

    today = timezone.now().date()

    attendance = Attendance.objects.filter(
        employee=emp,
        date=today
    ).first()

    if attendance and not attendance.check_out:
        attendance.check_out = timezone.now()
        attendance.save()

    return redirect('attendance')


# =======================
# ADMIN ATTENDANCE VIEW
# =======================
@login_required
def admin_attendance(request):
    if request.user.role != 'admin':
        return redirect('home')

    records = Attendance.objects.select_related(
        'employee', 'employee__user'
    ).all().order_by('-date')

    return render(request, 'attendance_list.html', {
        'records': records
    })

# profile
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from .models import Employee

@login_required
def employee_profile(request):
    emp = Employee.objects.filter(user=request.user).first()

    if not emp:
        return redirect('employee_dashboard')

    if request.method == 'POST':

        # ✅ ALLOWED FIELDS ONLY
        emp.phone = request.POST.get('phone')
        emp.razorpay_contact = request.POST.get('razorpay_contact')
        emp.razorpay_fund_account = request.POST.get('razorpay_fund_account')

        if request.FILES.get('profile_pic'):
            emp.profile_pic = request.FILES.get('profile_pic')

        emp.save()
        return redirect('employee_profile')

    return render(request, 'profile.html', {'emp': emp})


@login_required
def employee_profile(request):
    emp = Employee.objects.filter(user=request.user).first()

    if not emp:
        return redirect('employee_dashboard')

    return render(request, 'profile.html', {'emp': emp})

@login_required
def notifications(request):
    notifications = request.user.notification_set.all().order_by('-created_at')

    unread_notifications = request.user.notification_set.filter(is_read=False).count()

    return render(request, 'notifications.html', {
        'notifications': notifications,
        'unread_notifications': unread_notifications
    })


# payslip

def generate_payslip(request, emp_id):
    emp = Employee.objects.get(id=emp_id)

    if request.method == 'POST':
        Payslip.objects.create(
            employee=emp,  # ✅ LINK ONLY
            month=request.POST.get('month'),
            year=request.POST.get('year'),
            basic_salary=request.POST.get('basic_salary'),
            bonus=request.POST.get('bonus') or 0,
            deductions=request.POST.get('deductions') or 0,
        )
        return redirect('employee_list')

    return render(request, 'generate_payslip.html', {'emp': emp})

from django.contrib.auth.decorators import login_required
from .models import Employee, Payslip   # ✅ FIX ADDED

@login_required
def employee_payslips(request):
    emp = Employee.objects.get(user=request.user)
    payslips = Payslip.objects.filter(employee=emp)

    return render(request, 'payslips.html', {'payslips': payslips})


# admin side payslip
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from .models import Payslip

@login_required
def admin_payslips(request):
    if request.user.role not in ['admin', 'hr']:
        return redirect('home')

    payslips = Payslip.objects.select_related('employee', 'employee__user')

    return render(request, 'payslips.html', {'payslips': payslips})


# download payslip

from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required

from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet


@login_required
def download_payslip(request, payslip_id):
    payslip = get_object_or_404(Payslip, id=payslip_id)
    emp = payslip.employee

    # 🔒 Security check
    if request.user.role not in ['admin', 'hr']:
        user_emp = Employee.objects.get(user=request.user)
        if payslip.employee != user_emp:
            return HttpResponse("Unauthorized", status=403)

    # 📄 PDF response
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="Payslip_{emp.emp_id}.pdf"'

    doc = SimpleDocTemplate(response)
    styles = getSampleStyleSheet()

    content = []

    # =======================
    # 🏢 HEADER
    # =======================
    content.append(Paragraph("YOUR COMPANY NAME", styles['Title']))
    content.append(Spacer(1, 10))
    content.append(Paragraph("EMPLOYEE PAYSLIP", styles['Heading2']))
    content.append(Spacer(1, 20))

    # =======================
    # 👤 EMPLOYEE DETAILS TABLE
    # =======================
    employee_data = [
        ["Name", emp.user.username],
        ["Employee ID", emp.emp_id],
        ["Department", emp.department],
        ["Designation", emp.designation],
    ]

    emp_table = Table(employee_data, colWidths=[150, 250])
    emp_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))

    content.append(emp_table)
    content.append(Spacer(1, 20))

    # =======================
    # 💰 SALARY DETAILS TABLE
    # =======================
    net_salary = payslip.basic_salary + payslip.bonus - payslip.deductions

    salary_data = [
        ["Description", "Amount (₹)"],
        ["Basic Salary", payslip.basic_salary],
        ["Bonus", payslip.bonus],
        ["Deductions", payslip.deductions],
        ["Net Salary", net_salary],
    ]

    salary_table = Table(salary_data, colWidths=[200, 200])
    salary_table.setStyle(TableStyle([
        # Header
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),

        # Alignment
        ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),

        # Grid
        ('GRID', (0, 0), (-1, -1), 1, colors.black),

        # Highlight Net Salary
        ('BACKGROUND', (0, -1), (-1, -1), colors.lightgreen),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),

        ('PADDING', (0, 0), (-1, -1), 8),
    ]))

    content.append(salary_table)
    content.append(Spacer(1, 20))

    # =======================
    # 📅 FOOTER
    # =======================
    content.append(Paragraph(
        f"Month: {payslip.month} {payslip.year}",
        styles['Normal']
    ))
    content.append(Spacer(1, 10))
    content.append(Paragraph(
        "This is a system-generated payslip. No signature required.",
        styles['Italic']
    ))

    # Build PDF
    doc.build(content)

    return response