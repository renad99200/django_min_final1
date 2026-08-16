from django.urls import path

from . import views

app_name = "enrollments"

urlpatterns = [
    path("<int:pk>/edit/", views.edit_enrollment, name="edit_enrollment"),
    path("<int:pk>/delete/", views.delete_enrollment, name="delete_enrollment"),
]
