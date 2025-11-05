import os
import django
from faker import Faker

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'feedback_config.settings')
django.setup()

from feedback.models import Subject, Teacher, Student
from django.contrib.auth.models import User

fake = Faker()

# Clear existing data
Subject.objects.all().delete()
Teacher.objects.all().delete()

# Create subjects and teachers
subjects_data = [
    'Mathematics', 'Physics', 'Chemistry', 'Biology',
    'English Literature', 'History', 'Geography', 'Economics',
    'Computer Science', 'Psychology'
]

for subject_name in subjects_data:
    subject = Subject.objects.create(
        name=subject_name,
        description=f"Learn {subject_name} with expert instructors"
    )
    
    teacher = Teacher.objects.create(
        name=fake.name(),
        subject=subject,
        email=fake.email(),
        performance_score=0.0
    )
    print(f"✓ Created {teacher.name} for {subject_name}")

# Create sample student if not exists
if not User.objects.filter(username='student1').exists():
    user = User.objects.create_user(
        username='student1',
        email='student1@example.com',
        password='student123',
        first_name='John',
        last_name='Doe'
    )
    Student.objects.create(
        user=user,
        enrollment_number='STU001'
    )
    print("✓ Created sample student")

print("\n Seed data created successfully!")