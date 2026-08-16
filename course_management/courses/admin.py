from django.contrib import admin

from .models import Category, Course, Enrollment, Instructor


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "course_count")
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}

    @admin.display(description="Courses")
    def course_count(self, obj):
        return obj.courses.count()


@admin.register(Instructor)
class InstructorAdmin(admin.ModelAdmin):
    list_display = ("name", "title", "user", "course_count", "created_at")
    search_fields = ("name", "title", "user__username", "user__email")
    list_filter = ("created_at",)
    autocomplete_fields = ("user",)


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("title", "instructor", "category", "level", "enrolled_count", "created_at")
    search_fields = ("title", "description", "instructor__name")
    list_filter = ("category", "level", "instructor")
    prepopulated_fields = {"slug": ("title",)}
    ordering = ("-created_at",)
    autocomplete_fields = ("instructor", "category")


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ("student", "course", "status", "enrolled_at")
    list_filter = ("status", "enrolled_at", "course__category")
    search_fields = ("student__user__username", "course__title")
    autocomplete_fields = ("student", "course")
