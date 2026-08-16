from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.urls import reverse

from .forms import StudentRegistrationForm, StudentProfileForm
from .models import Student


def register(request):
    """Public registration page. Anyone who registers here becomes a Student."""
    if request.user.is_authenticated:
        return redirect("accounts:profile")

    if request.method == "POST":
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome aboard, {user.first_name or user.username}! Your account was created.")
            return redirect("accounts:profile")
    else:
        form = StudentRegistrationForm()

    return render(request, "accounts/register.html", {"form": form})


@login_required
def profile(request):
    """Profile page for the logged-in student, showing their enrollments.

    Instructor-only accounts (with no Student profile) don't get a student
    profile auto-created here -- they're redirected to their dashboard.
    """
    if not hasattr(request.user, "student_profile"):
        if hasattr(request.user, "instructor_profile"):
            messages.info(request, "Instructor accounts don't have a student profile. Here's your dashboard instead.")
            return redirect("instructor:instructor_dashboard")
        Student.objects.create(user=request.user)

    student = request.user.student_profile
    enrollments = student.enrollments.select_related("course", "course__instructor", "course__category")

    if request.method == "POST":
        form = StudentProfileForm(request.POST, request.FILES, instance=student, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile has been updated.")
            return redirect("accounts:profile")
    else:
        form = StudentProfileForm(instance=student, user=request.user)

    context = {
        "student": student,
        "enrollments": enrollments,
        "form": form,
        "is_instructor": hasattr(request.user, "instructor_profile"),
    }
    return render(request, "accounts/profile.html", context)
