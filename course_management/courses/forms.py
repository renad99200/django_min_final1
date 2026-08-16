from django import forms

from .models import Course, Enrollment


class EnrollmentForm(forms.ModelForm):
    """A minimal ModelForm used to enroll the current student into a course.

    The student and course are never taken from user-submitted form data;
    they are set securely in the view from request.user / the URL, so a
    student can never enroll "as" someone else or into an arbitrary course
    just by tampering with form fields.
    """

    class Meta:
        model = Enrollment
        fields = []


class CourseForm(forms.ModelForm):
    """Used by instructors to create/edit their own courses."""

    class Meta:
        model = Course
        fields = [
            "title",
            "description",
            "category",
            "thumbnail",
            "level",
            "duration_hours",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 6}),
        }


class CourseSearchForm(forms.Form):
    """Search + filter form used on the course list page (GET request)."""

    q = forms.CharField(required=False, label="Search")
    category = forms.CharField(required=False)
    instructor = forms.CharField(required=False)
