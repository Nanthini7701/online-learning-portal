from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.contrib.auth.models import Group
from users.models import Profile
from courses.models import Course


# -------------------------
# LOGIN
# -------------------------
def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)

            # ✅ ensure profile exists
            profile, created = Profile.objects.get_or_create(user=user)

            # ✅ role based redirect
            if profile.role == "Teacher":
                return redirect("users:teacher_dashboard")
            else:
                return redirect("users:student_dashboard")

        messages.error(request, "Invalid username or password")

    return render(request, "users/login.html")


# -------------------------
# LOGOUT
# -------------------------
@login_required
def logout_view(request):
    logout(request)
    return redirect("users:login")


# -------------------------
# STUDENT REGISTER
# -------------------------
def student_register(request):
    form = UserCreationForm()

    for field in form.fields.values():
        field.widget.attrs.update({"class": "form-control"})

    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()

            # ✅ group
            group, _ = Group.objects.get_or_create(name="Student")
            user.groups.add(group)

            # ✅ profile with role
            Profile.objects.create(user=user, role="Student")

            messages.success(request, "Student account created successfully")
            return redirect("users:login")

    return render(request, "users/student_register.html", {"form": form})


# -------------------------
# TEACHER REGISTER
# -------------------------
def teacher_register(request):
    form = UserCreationForm()

    for field in form.fields.values():
        field.widget.attrs.update({"class": "form-control"})

    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()

            # ✅ group
            group, _ = Group.objects.get_or_create(name="Teacher")
            user.groups.add(group)

            # ✅ profile with role
            Profile.objects.create(user=user, role="Teacher")

            messages.success(request, "Teacher account created successfully")
            return redirect("users:login")

    return render(request, "users/teacher_register.html", {"form": form})


# -------------------------
# STUDENT DASHBOARD
# -------------------------
@login_required
def student_dashboard(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)

    enrolled_courses = Course.objects.filter(
        enrollment__user=request.user
    ).distinct()

    return render(request, "users/student_dashboard.html", {
        "profile": profile,
        "courses": enrolled_courses,
    })


# -------------------------
# TEACHER DASHBOARD
# -------------------------
@login_required
def teacher_dashboard(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)

    return render(request, "users/teacher_dashboard.html", {
        "profile": profile
    })
