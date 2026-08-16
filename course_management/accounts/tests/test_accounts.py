from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from accounts.models import Student
from courses.models import Category, Course, Instructor


class RegistrationTests(TestCase):
    def test_registration_creates_user_and_student(self):
        url = reverse("accounts:register")
        response = self.client.post(url, {
            "username": "newstudent",
            "first_name": "New",
            "last_name": "Student",
            "email": "newstudent@example.com",
            "password1": "StrongPass123!",
            "password2": "StrongPass123!",
        })
        self.assertEqual(response.status_code, 302)
        user = User.objects.get(username="newstudent")
        self.assertTrue(Student.objects.filter(user=user).exists())
        # user should be automatically logged in after registering
        self.assertTrue(user.is_authenticated)

    def test_registration_rejects_duplicate_email(self):
        User.objects.create_user(username="existing", email="dupe@example.com", password="Whatever123!")
        url = reverse("accounts:register")
        response = self.client.post(url, {
            "username": "another",
            "first_name": "A",
            "last_name": "B",
            "email": "dupe@example.com",
            "password1": "StrongPass123!",
            "password2": "StrongPass123!",
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="another").exists())

    def test_registration_password_mismatch_shows_error(self):
        url = reverse("accounts:register")
        response = self.client.post(url, {
            "username": "mismatch",
            "first_name": "A",
            "last_name": "B",
            "email": "mismatch@example.com",
            "password1": "StrongPass123!",
            "password2": "DifferentPass123!",
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="mismatch").exists())


class LoginLogoutTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="loginuser", password="StrongPass123!")
        Student.objects.create(user=self.user)

    def test_login_success(self):
        response = self.client.post(reverse("accounts:login"), {
            "username": "loginuser", "password": "StrongPass123!",
        })
        self.assertEqual(response.status_code, 302)

    def test_login_wrong_password_fails(self):
        response = self.client.post(reverse("accounts:login"), {
            "username": "loginuser", "password": "WrongPassword!",
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.wsgi_request.user.is_authenticated)

    def test_logout(self):
        self.client.login(username="loginuser", password="StrongPass123!")
        response = self.client.post(reverse("accounts:logout"))
        self.assertEqual(response.status_code, 302)


class ProfileTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="profileuser", password="StrongPass123!")
        self.student = Student.objects.create(user=self.user)

    def test_profile_requires_login(self):
        response = self.client.get(reverse("accounts:profile"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)

    def test_profile_accessible_when_logged_in(self):
        self.client.login(username="profileuser", password="StrongPass123!")
        response = self.client.get(reverse("accounts:profile"))
        self.assertEqual(response.status_code, 200)

    def test_instructor_only_account_redirected_from_profile(self):
        instr_user = User.objects.create_user(username="instr1", password="StrongPass123!")
        Instructor.objects.create(user=instr_user, name="Instr One")
        self.client.login(username="instr1", password="StrongPass123!")
        response = self.client.get(reverse("accounts:profile"))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Student.objects.filter(user=instr_user).exists())
