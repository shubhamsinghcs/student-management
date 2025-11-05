from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator

class Subject(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']


class Teacher(models.Model):
    name = models.CharField(max_length=100)
    subject = models.OneToOneField(Subject, on_delete=models.CASCADE, related_name='teacher')
    email = models.EmailField(unique=True)
    performance_score = models.FloatField(default=0.0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.subject.name}"

    class Meta:
        ordering = ['name']

    def get_average_rating(self):
        feedbacks = self.feedback_set.all()
        if feedbacks.exists():
            return round(sum([f.rating for f in feedbacks]) / feedbacks.count(), 1)
        return 0.0

    def get_performance_level(self):
        avg = self.get_average_rating()
        if avg >= 4.5:
            return "Excellent"
        elif avg >= 3.5:
            return "Good"
        elif avg >= 2.5:
            return "Average"
        else:
            return "Needs Improvement"


class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    enrollment_number = models.CharField(max_length=20, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.enrollment_number}"


class Feedback(models.Model):
    RATING_CHOICES = [
        (1, '1 - Poor'),
        (2, '2 - Fair'),
        (3, '3 - Good'),
        (4, '4 - Very Good'),
        (5, '5 - Excellent'),
    ]

    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    rating = models.IntegerField(
        choices=RATING_CHOICES,
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comments = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.student.user.username} - {self.teacher.name} - {self.rating}/5"

    class Meta:
        ordering = ['-created_at']
        unique_together = ['student', 'teacher']