from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Count, Q
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render

from accounts.models import Student

from .forms import CourseForm, EnrollmentForm
from .models import Category, Course, Enrollment, Instructor


def home(request):
    """Public homepage: hero, featured courses, categories, instructors, stats."""
    featured_courses = (
        Course.objects.select_related("instructor", "category")
        .annotate(enrolled_total=Count("enrollments"))
        .order_by("-created_at")[:6]
    )
    categories = Category.objects.annotate(course_total=Count("courses"))[:8]
    instructors = Instructor.objects.annotate(course_total=Count("courses")).order_by(
        "-course_total"
    )[:4]

    stats = {
        "courses": Course.objects.count(),
        "students": Student.objects.count(),
        "instructors": Instructor.objects.count(),
        "enrollments": Enrollment.objects.count(),
    }

    context = {
        "featured_courses": featured_courses,
        "categories": categories,
        "instructors": instructors,
        "stats": stats,
    }
    return render(request, "courses/home.html", context)


def course_list(request):
    """Public course list with search + category + instructor filtering."""
    courses = Course.objects.select_related("instructor", "category").annotate(
        enrolled_total=Count("enrollments")
    )

    query = request.GET.get("q", "").strip()
    category_id = request.GET.get("category", "").strip()
    instructor_id = request.GET.get("instructor", "").strip()

    if query:
        courses = courses.filter(title__icontains=query)

    if category_id.isdigit():
        courses = courses.filter(category_id=category_id)

    if instructor_id.isdigit():
        courses = courses.filter(instructor_id=instructor_id)

    categories = Category.objects.all()
    instructors = Instructor.objects.all()

    context = {
        "courses": courses,
        "categories": categories,
        "instructors": instructors,
        "query": query,
        "selected_category": category_id,
        "selected_instructor": instructor_id,
    }
    return render(request, "courses/course_list.html", context)


def course_detail(request, pk):
    """Public course detail page."""
    course = get_object_or_404(
        Course.objects.select_related("instructor", "category"), pk=pk
    )
    enrolled_students = Student.objects.filter(
        enrollments__course=course
    ).select_related("user")

    is_enrolled = False
    if request.user.is_authenticated and hasattr(request.user, "student_profile"):
        is_enrolled = Enrollment.objects.filter(
            student=request.user.student_profile, course=course
        ).exists()

    context = {
        "course": course,
        "enrolled_students": enrolled_students,
        "is_enrolled": is_enrolled,
        "is_student": hasattr(request.user, "student_profile") if request.user.is_authenticated else False,
    }
    return render(request, "courses/course_detail.html", context)


def instructor_detail(request, pk):
    """Public instructor profile page listing all of their courses."""
    instructor = get_object_or_404(Instructor, pk=pk)
    courses = instructor.courses.select_related("category").annotate(
        enrolled_total=Count("enrollments")
    )
    return render(
        request, "courses/instructor_detail.html", {"instructor": instructor, "courses": courses}
    )


# ---------------------------------------------------------------------------
# Enrollment (student-only actions)
# ---------------------------------------------------------------------------

def _require_student(request):
    """Return the Student for request.user, or None if they aren't a student."""
    if not request.user.is_authenticated:
        return None
    return getattr(request.user, "student_profile", None)


@login_required
def enroll(request, course_id):
    """Enroll the logged-in student into a course. Student + course come from
    request.user / the URL only -- never from submitted form data."""
    course = get_object_or_404(Course, pk=course_id)
    student = _require_student(request)
    if student is None:
        messages.error(request, "Only student accounts can enroll in courses.")
        return redirect("courses:course_detail", pk=course.pk)

    if Enrollment.objects.filter(student=student, course=course).exists():
        messages.warning(request, "You are already enrolled in this course.")
        return redirect("courses:course_detail", pk=course.pk)

    if request.method == "POST":
        form = EnrollmentForm(request.POST)
        if form.is_valid():
            enrollment = form.save(commit=False)
            enrollment.student = student
            enrollment.course = course
            try:
                enrollment.save()
            except Exception:
                messages.error(request, "You are already enrolled in this course.")
                return redirect("courses:course_detail", pk=course.pk)
            messages.success(request, f"You are now enrolled in {course.title}.")
            return redirect("accounts:profile")
    else:
        form = EnrollmentForm()

    return render(request, "courses/enroll_confirm.html", {"course": course, "form": form})


@login_required
def edit_enrollment(request, pk):
    """Allow a student to change the status of their OWN enrollment."""
    enrollment = get_object_or_404(Enrollment, pk=pk)
    student = _require_student(request)

    if student is None or enrollment.student_id != student.id:
        return HttpResponseForbidden("You are not allowed to edit this enrollment.")

    if request.method == "POST":
        status = request.POST.get("status")
        valid_statuses = {choice for choice, _ in Enrollment.STATUS_CHOICES}
        if status in valid_statuses:
            enrollment.status = status
            enrollment.save()
            messages.success(request, "Enrollment updated.")
        else:
            messages.error(request, "Invalid status selected.")
        return redirect("accounts:profile")

    return render(request, "courses/enrollment_edit.html", {"enrollment": enrollment})


@login_required
def delete_enrollment(request, pk):
    """Allow a student to cancel their OWN enrollment. POST only."""
    enrollment = get_object_or_404(Enrollment, pk=pk)
    student = _require_student(request)

    if student is None or enrollment.student_id != student.id:
        return HttpResponseForbidden("You are not allowed to cancel this enrollment.")

    if request.method == "POST":
        course_title = enrollment.course.title
        enrollment.delete()
        messages.success(request, f"Your enrollment in {course_title} was cancelled.")
        return redirect("accounts:profile")

    return render(request, "courses/enrollment_delete_confirm.html", {"enrollment": enrollment})


# ---------------------------------------------------------------------------
# Instructor dashboard (instructor-only actions)
# ---------------------------------------------------------------------------

def _require_instructor(request):
    if not request.user.is_authenticated:
        return None
    return getattr(request.user, "instructor_profile", None)


@login_required
def instructor_dashboard(request):
    instructor = _require_instructor(request)
    if instructor is None:
        return HttpResponseForbidden("Only instructor accounts can access the dashboard.")

    courses = instructor.courses.annotate(enrolled_total=Count("enrollments")).order_by("-created_at")
    total_students = Enrollment.objects.filter(course__instructor=instructor).values("student").distinct().count()

    context = {
        "instructor": instructor,
        "courses": courses,
        "course_count": courses.count(),
        "total_students": total_students,
    }
    return render(request, "courses/instructor_dashboard.html", context)


@login_required
def course_create(request):
    instructor = _require_instructor(request)
    if instructor is None:
        return HttpResponseForbidden("Only instructor accounts can create courses.")

    if request.method == "POST":
        form = CourseForm(request.POST, request.FILES)
        if form.is_valid():
            course = form.save(commit=False)
            course.instructor = instructor
            course.save()
            messages.success(request, f'Course "{course.title}" was created.')
            return redirect("instructor:instructor_dashboard")
    else:
        form = CourseForm()

    return render(request, "courses/course_form.html", {"form": form, "mode": "create"})


def _get_owned_course_or_403(request, pk):
    instructor = _require_instructor(request)
    course = get_object_or_404(Course, pk=pk)
    if instructor is None or course.instructor_id != instructor.id:
        raise PermissionDenied("You may only manage your own courses.")
    return course


@login_required
def course_update(request, pk):
    try:
        course = _get_owned_course_or_403(request, pk)
    except PermissionDenied as exc:
        return HttpResponseForbidden(str(exc))

    if request.method == "POST":
        form = CourseForm(request.POST, request.FILES, instance=course)
        if form.is_valid():
            form.save()
            messages.success(request, f'Course "{course.title}" was updated.')
            return redirect("instructor:instructor_dashboard")
    else:
        form = CourseForm(instance=course)

    return render(request, "courses/course_form.html", {"form": form, "mode": "edit", "course": course})


@login_required
def course_delete(request, pk):
    try:
        course = _get_owned_course_or_403(request, pk)
    except PermissionDenied as exc:
        return HttpResponseForbidden(str(exc))

    if request.method == "POST":
        title = course.title
        course.delete()
        messages.success(request, f'Course "{title}" was deleted.')
        return redirect("instructor:instructor_dashboard")

    return render(request, "courses/course_delete_confirm.html", {"course": course})


# ---------------------------------------------------------------------------
# Error handlers
# ---------------------------------------------------------------------------

def custom_404(request, exception=None):
    return render(request, "404.html", status=404)


def custom_403(request, exception=None):
    return render(request, "403.html", status=403)
