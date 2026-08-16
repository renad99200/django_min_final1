from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.db import transaction

from accounts.models import Student
from courses.models import Category, Course, Enrollment, Instructor


class Command(BaseCommand):
    help = "Populate the database with demo categories, instructors, courses, students and enrollments."

    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write("Seeding demo data...")

        categories_data = [
            ("Programming", "Learn to build software, from the basics to advanced topics."),
            ("Design", "UI/UX, graphic design, and creative tools."),
            ("Business", "Marketing, management, and entrepreneurship."),
            ("Data Science", "Data analysis, statistics, and machine learning."),
        ]
        categories = {}
        for name, desc in categories_data:
            cat, _ = Category.objects.get_or_create(name=name, defaults={"description": desc})
            categories[name] = cat
        self.stdout.write(self.style.SUCCESS(f"  {len(categories)} categories ready"))

        instructors_data = [
            ("instructor_amina", "Amina Farouk", "Senior Python Developer",
             "Amina has spent over a decade building backend systems and loves teaching Python and Django to beginners."),
            ("instructor_omar", "Omar Haddad", "Product Designer",
             "Omar is a product designer who has worked with startups on UI/UX and design systems."),
            ("instructor_sara", "Sara Youssef", "Marketing Strategist",
             "Sara helps businesses grow through digital marketing and has taught business courses for 5 years."),
        ]
        instructors = {}
        for username, name, title, bio in instructors_data:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={"first_name": name.split()[0], "last_name": name.split()[-1], "email": f"{username}@coursehub.demo"},
            )
            if created:
                user.set_password("Instructor123!")
                user.save()
            instructor, _ = Instructor.objects.get_or_create(
                user=user, defaults={"name": name, "title": title, "bio": bio}
            )
            instructors[username] = instructor
        self.stdout.write(self.style.SUCCESS(f"  {len(instructors)} instructors ready"))

        courses_data = [
            ("Python for Beginners", "instructor_amina", "Programming", "beginner", 12,
             "A gentle introduction to Python programming, covering variables, loops, functions and more."),
            ("Django Web Development", "instructor_amina", "Programming", "intermediate", 20,
             "Build real web applications with Django, from models to deployment."),
            ("UI/UX Design Fundamentals", "instructor_omar", "Design", "beginner", 10,
             "Learn the principles of good UI/UX design and how to design user-friendly interfaces."),
            ("Advanced Prototyping", "instructor_omar", "Design", "advanced", 8,
             "Take your prototyping skills to the next level with advanced tools and techniques."),
            ("Digital Marketing 101", "instructor_sara", "Business", "beginner", 6,
             "An introduction to digital marketing channels, strategy, and analytics."),
            ("Data Analysis with Python", "instructor_amina", "Data Science", "intermediate", 15,
             "Use Python and pandas to clean, analyze, and visualize real-world data."),
        ]
        courses = {}
        for title, instr_key, cat_name, level, hours, desc in courses_data:
            course, _ = Course.objects.get_or_create(
                title=title,
                defaults={
                    "description": desc,
                    "instructor": instructors[instr_key],
                    "category": categories[cat_name],
                    "level": level,
                    "duration_hours": hours,
                },
            )
            courses[title] = course
        self.stdout.write(self.style.SUCCESS(f"  {len(courses)} courses ready"))

        students_data = [
            ("student_karim", "Karim", "Aziz"),
            ("student_lina", "Lina", "Mostafa"),
            ("student_yusuf", "Yusuf", "Ibrahim"),
        ]
        students = {}
        for username, first, last in students_data:
            user, created = User.objects.get_or_create(
                username=username, defaults={"first_name": first, "last_name": last, "email": f"{username}@coursehub.demo"}
            )
            if created:
                user.set_password("Student123!")
                user.save()
            student, _ = Student.objects.get_or_create(user=user, defaults={"bio": f"Hi, I'm {first}! Excited to learn on CourseHub."})
            students[username] = student
        self.stdout.write(self.style.SUCCESS(f"  {len(students)} students ready"))

        enrollments_data = [
            ("student_karim", "Python for Beginners"),
            ("student_karim", "Django Web Development"),
            ("student_lina", "UI/UX Design Fundamentals"),
            ("student_lina", "Digital Marketing 101"),
            ("student_yusuf", "Data Analysis with Python"),
            ("student_yusuf", "Python for Beginners"),
        ]
        created_count = 0
        for student_key, course_title in enrollments_data:
            _, created = Enrollment.objects.get_or_create(
                student=students[student_key], course=courses[course_title]
            )
            created_count += 1 if created else 0
        self.stdout.write(self.style.SUCCESS(f"  Enrollments ready ({created_count} newly created)"))

        self.stdout.write(self.style.SUCCESS("\nDemo data seeded successfully!"))
        self.stdout.write("Demo instructor logins (password: Instructor123!):")
        for username, _ in [(u, n) for u, n, *_ in instructors_data]:
            self.stdout.write(f"  - {username}")
        self.stdout.write("Demo student logins (password: Student123!):")
        for username, *_ in students_data:
            self.stdout.write(f"  - {username}")
