from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from accounts.models import Student
from courses.models import Category, Course, Enrollment, Instructor


def make_instructor(username="teacher", name="Teacher One"):
    user = User.objects.create_user(username=username, password="StrongPass123!")
    return Instructor.objects.create(user=user, name=name)


def make_student(username="student", password="StrongPass123!"):
    user = User.objects.create_user(username=username, password=password)
    return Student.objects.create(user=user)


class CourseListDetailTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Programming")
        self.instructor = make_instructor()
        self.course = Course.objects.create(
            title="Intro to Testing",
            description="Learn to test Django apps.",
            instructor=self.instructor,
            category=self.category,
            level="beginner",
        )

    def test_course_list_status_ok(self):
        response = self.client.get(reverse("courses:course_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Intro to Testing")

    def test_course_list_empty_state(self):
        Course.objects.all().delete()
        response = self.client.get(reverse("courses:course_list"))
        self.assertContains(response, "No courses found")

    def test_course_search_filters_results(self):
        Course.objects.create(
            title="Another Course", description="x", instructor=self.instructor, category=self.category
        )
        response = self.client.get(reverse("courses:course_list"), {"q": "Testing"})
        self.assertContains(response, "Intro to Testing")
        self.assertNotContains(response, "Another Course")

    def test_course_category_filter(self):
        other_cat = Category.objects.create(name="Design")
        Course.objects.create(
            title="Design Basics", description="x", instructor=self.instructor, category=other_cat
        )
        response = self.client.get(reverse("courses:course_list"), {"category": self.category.id})
        self.assertContains(response, "Intro to Testing")
        self.assertNotContains(response, "Design Basics")

    def test_course_instructor_filter(self):
        other_instructor = make_instructor(username="teacher2", name="Teacher Two")
        Course.objects.create(
            title="Other Teacher Course", description="x", instructor=other_instructor
        )
        response = self.client.get(reverse("courses:course_list"), {"instructor": self.instructor.id})
        self.assertContains(response, "Intro to Testing")
        self.assertNotContains(response, "Other Teacher Course")

    def test_course_detail_status_ok(self):
        response = self.client.get(reverse("courses:course_detail", args=[self.course.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Intro to Testing")

    def test_course_detail_404_for_missing_course(self):
        response = self.client.get(reverse("courses:course_detail", args=[9999]))
        self.assertEqual(response.status_code, 404)

    def test_instructor_detail_status_ok(self):
        response = self.client.get(reverse("instructors:instructor_detail", args=[self.instructor.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Teacher One")


class EnrollmentTests(TestCase):
    def setUp(self):
        self.instructor = make_instructor()
        self.course = Course.objects.create(
            title="Enroll Me", description="desc", instructor=self.instructor
        )
        self.student = make_student(username="enroller")

    def test_enroll_requires_login(self):
        response = self.client.post(reverse("courses:enroll", args=[self.course.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)

    def test_enroll_success(self):
        self.client.login(username="enroller", password="StrongPass123!")
        response = self.client.post(reverse("courses:enroll", args=[self.course.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Enrollment.objects.filter(student=self.student, course=self.course).exists())

    def test_duplicate_enrollment_prevented_via_view(self):
        self.client.login(username="enroller", password="StrongPass123!")
        self.client.post(reverse("courses:enroll", args=[self.course.pk]))
        self.client.post(reverse("courses:enroll", args=[self.course.pk]))
        count = Enrollment.objects.filter(student=self.student, course=self.course).count()
        self.assertEqual(count, 1)

    def test_duplicate_enrollment_prevented_at_db_level(self):
        Enrollment.objects.create(student=self.student, course=self.course)
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Enrollment.objects.create(student=self.student, course=self.course)

    def test_edit_enrollment_owner_can_edit(self):
        enrollment = Enrollment.objects.create(student=self.student, course=self.course)
        self.client.login(username="enroller", password="StrongPass123!")
        response = self.client.post(
            reverse("enrollments:edit_enrollment", args=[enrollment.pk]), {"status": "completed"}
        )
        self.assertEqual(response.status_code, 302)
        enrollment.refresh_from_db()
        self.assertEqual(enrollment.status, "completed")

    def test_edit_enrollment_non_owner_forbidden(self):
        enrollment = Enrollment.objects.create(student=self.student, course=self.course)
        other_student = make_student(username="other_student")
        self.client.login(username="other_student", password="StrongPass123!")
        response = self.client.post(
            reverse("enrollments:edit_enrollment", args=[enrollment.pk]), {"status": "completed"}
        )
        self.assertEqual(response.status_code, 403)
        enrollment.refresh_from_db()
        self.assertEqual(enrollment.status, "active")

    def test_cancel_enrollment_owner_can_cancel(self):
        enrollment = Enrollment.objects.create(student=self.student, course=self.course)
        self.client.login(username="enroller", password="StrongPass123!")
        response = self.client.post(reverse("enrollments:delete_enrollment", args=[enrollment.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Enrollment.objects.filter(pk=enrollment.pk).exists())

    def test_cancel_enrollment_non_owner_forbidden(self):
        enrollment = Enrollment.objects.create(student=self.student, course=self.course)
        other_student = make_student(username="other_student2")
        self.client.login(username="other_student2", password="StrongPass123!")
        response = self.client.post(reverse("enrollments:delete_enrollment", args=[enrollment.pk]))
        self.assertEqual(response.status_code, 403)
        self.assertTrue(Enrollment.objects.filter(pk=enrollment.pk).exists())

    def test_cancel_enrollment_requires_post_not_get_deletion(self):
        enrollment = Enrollment.objects.create(student=self.student, course=self.course)
        self.client.login(username="enroller", password="StrongPass123!")
        response = self.client.get(reverse("enrollments:delete_enrollment", args=[enrollment.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Enrollment.objects.filter(pk=enrollment.pk).exists())


class InstructorAuthorizationTests(TestCase):
    def setUp(self):
        self.instructor1 = make_instructor(username="inst1", name="Instructor One")
        self.instructor2 = make_instructor(username="inst2", name="Instructor Two")
        self.course = Course.objects.create(
            title="Owned By Instructor 1", description="desc", instructor=self.instructor1
        )
        self.student = make_student(username="regular_student")

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse("instructor:instructor_dashboard"))
        self.assertEqual(response.status_code, 302)

    def test_student_cannot_access_dashboard(self):
        self.client.login(username="regular_student", password="StrongPass123!")
        response = self.client.get(reverse("instructor:instructor_dashboard"))
        self.assertEqual(response.status_code, 403)

    def test_instructor_sees_own_courses_on_dashboard(self):
        self.client.login(username="inst1", password="StrongPass123!")
        response = self.client.get(reverse("instructor:instructor_dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Owned By Instructor 1")

    def test_instructor_can_create_course(self):
        self.client.login(username="inst1", password="StrongPass123!")
        response = self.client.post(reverse("courses:course_create"), {
            "title": "Brand New Course",
            "description": "A great new course",
            "level": "beginner",
        })
        self.assertEqual(response.status_code, 302)
        course = Course.objects.get(title="Brand New Course")
        self.assertEqual(course.instructor, self.instructor1)

    def test_instructor_can_edit_own_course(self):
        self.client.login(username="inst1", password="StrongPass123!")
        response = self.client.post(reverse("courses:course_update", args=[self.course.pk]), {
            "title": "Updated Title",
            "description": "Updated description",
            "level": "beginner",
        })
        self.assertEqual(response.status_code, 302)
        self.course.refresh_from_db()
        self.assertEqual(self.course.title, "Updated Title")

    def test_instructor_cannot_edit_others_course(self):
        self.client.login(username="inst2", password="StrongPass123!")
        response = self.client.post(reverse("courses:course_update", args=[self.course.pk]), {
            "title": "Hacked Title",
            "description": "desc",
            "level": "beginner",
        })
        self.assertEqual(response.status_code, 403)
        self.course.refresh_from_db()
        self.assertEqual(self.course.title, "Owned By Instructor 1")

    def test_instructor_can_delete_own_course(self):
        self.client.login(username="inst1", password="StrongPass123!")
        response = self.client.post(reverse("courses:course_delete", args=[self.course.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Course.objects.filter(pk=self.course.pk).exists())

    def test_instructor_cannot_delete_others_course(self):
        self.client.login(username="inst2", password="StrongPass123!")
        response = self.client.post(reverse("courses:course_delete", args=[self.course.pk]))
        self.assertEqual(response.status_code, 403)
        self.assertTrue(Course.objects.filter(pk=self.course.pk).exists())
