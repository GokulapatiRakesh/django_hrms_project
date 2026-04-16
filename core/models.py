from django.db import models
from django.conf import settings

class Employee(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    department = models.CharField(max_length=100)
    designation = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    emp_id = models.CharField(max_length=20, blank=True, null=True)
    date_of_joining = models.DateField(blank=True, null=True)
    gender = models.CharField(max_length=10, blank=True, null=True)

    profile_pic = models.ImageField(upload_to='profile_pics/', blank=True, null=True)

    # Razorpay
    razorpay_contact = models.CharField(max_length=100, blank=True, null=True)
    razorpay_fund_account = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return self.user.username
    


    # attendance

from django.utils import timezone

class Attendance(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    date = models.DateField(default=timezone.now)
    check_in = models.DateTimeField(null=True, blank=True)
    check_out = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.employee.user.username} - {self.date}"
    

# leave
class Leave(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    leave_type = models.CharField(max_length=20)
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.TextField()
    
    status = models.CharField(
        max_length=20,
        default='Pending'
    )  # Pending / Approved / Rejected


# documents

from django.db import models
from django.conf import settings

class Document(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    file = models.FileField(upload_to='documents/')
    document_type = models.CharField(max_length=50)
    status = models.CharField(max_length=20, default='Pending')  # Pending / Approved / Rejected
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.document_type}"
    

    # payroll
class Payroll(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    salary = models.FloatField()
    bonus = models.FloatField(default=0)
    deductions = models.FloatField(default=0)
    month = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)

    def net_salary(self):
        return self.salary + self.bonus - self.deductions
    
# notification


class Notification(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.message
    


# payslip
class Payslip(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    month = models.CharField(max_length=20)
    year = models.IntegerField()

    basic_salary = models.FloatField()
    bonus = models.FloatField(default=0)
    deductions = models.FloatField(default=0)

    def net_salary(self):
        return self.basic_salary + self.bonus - self.deductions



    