from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages

from .models import User
from core.models import Employee

from django.shortcuts import render

def home(request):
    return render(request, 'home.html')
# =========================
# REGISTER VIEW
# =========================
def register_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        role = request.POST['role']

        # 🔴 Check if username already exists
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('register')

        # ✅ Create user
        user = User.objects.create_user(
            username=username,
            password=password,
            role=role
        )

        # ✅ Auto-create Employee profile
        if role == 'employee':
            Employee.objects.create(
                user=user,
                department='General',
                designation='Employee',
                phone='0000000000'
            )

        messages.success(request, "Registration successful! Please login.")
        return redirect('login')

    return render(request, 'register.html')


# =========================
# LOGIN VIEW
# =========================
def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)

            # 🔥 Role-based redirect
            if user.role == 'admin':
                return redirect('admin_dashboard')
            elif user.role == 'hr':
                return redirect('hr_dashboard')
            else:
                return redirect('employee_dashboard')
        else:
            messages.error(request, "Invalid username or password")
            return redirect('login')

    return render(request, 'login.html')


# =========================
# LOGOUT VIEW
# =========================
def logout_view(request):
    logout(request)
    return redirect('home')