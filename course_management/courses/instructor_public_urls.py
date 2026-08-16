from django.urls import path

from . import views

app_name = "instructors"

urlpatterns = [
    path("<int:pk>/", views.instructor_detail, name="instructor_detail"),
]
