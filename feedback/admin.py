from django.contrib import admin
from .models import Subject, Teacher, Student, Feedback

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ['name', 'created_at']
    search_fields = ['name']

@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ['name', 'subject', 'email', 'get_average_rating']
    search_fields = ['name', 'subject__name']
    readonly_fields = ['performance_score']

    def get_average_rating(self, obj):
        return f"{obj.get_average_rating()}/5"
    get_average_rating.short_description = 'Average Rating'

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['user', 'enrollment_number', 'created_at']
    search_fields = ['user__username', 'enrollment_number']

@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ['student', 'teacher', 'rating', 'created_at']
    list_filter = ['rating', 'created_at', 'subject']
    search_fields = ['student__user__username', 'teacher__name']
    readonly_fields = ['created_at', 'updated_at']