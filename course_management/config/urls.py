"""Root URL configuration for the Course Management System."""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from courses import views as course_views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", course_views.home, name="home"),
    path("courses/", include("courses.urls")),
    path("instructor/", include("courses.instructor_urls")),
    path("instructors/", include("courses.instructor_public_urls")),
    path("enrollments/", include("courses.enrollment_urls")),
    path("accounts/", include("accounts.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

handler404 = "courses.views.custom_404"
handler403 = "courses.views.custom_403"
