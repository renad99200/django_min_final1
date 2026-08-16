from django.conf import settings
from django.db import models


class Student(models.Model):
    """Extends Django's built-in User with student-specific profile info."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="student_profile"
    )
    bio = models.TextField(blank=True)
    avatar = models.ImageField(upload_to="student_avatars/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.user.get_username()

    @property
    def display_name(self):
        full = self.user.get_full_name()
        return full if full else self.user.username

    @property
    def initials(self):
        full = self.user.get_full_name().strip()
        if full:
            parts = full.split()
            if len(parts) == 1:
                return parts[0][0].upper()
            return (parts[0][0] + parts[-1][0]).upper()
        return self.user.username[0].upper()
