from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse
from .models import Student, Teacher, Subject, Feedback
from .forms import SignUpForm, FeedbackForm

# ---------------------------------
# Auth Views
# ---------------------------------
@require_http_methods(["GET", "POST"])
def signup(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    form = SignUpForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = User.objects.create_user(
            username=form.cleaned_data['username'],
            email=form.cleaned_data['email'],
            first_name=form.cleaned_data['first_name'],
            last_name=form.cleaned_data['last_name'],
            password=form.cleaned_data['password']
        )
        Student.objects.create(
            user=user,
            enrollment_number=form.cleaned_data['enrollment_number']
        )
        messages.success(request, 'Account created successfully! Please login.')
        return redirect('login')
    
    return render(request, 'feedback/signup.html', {'form': form})


@require_http_methods(["GET", "POST"])
def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user:
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'feedback/login.html')


@login_required(login_url='login')
def logout_view(request):
    logout(request)
    messages.success(request, 'Logged out successfully!')
    return redirect('login')


# ---------------------------------
# Dashboard
# ---------------------------------
@login_required(login_url='login')
def dashboard(request):
    teachers = Teacher.objects.all()
    
    for teacher in teachers:
        teacher.avg_rating = teacher.get_average_rating() or 0
        teacher.performance_level = teacher.get_performance_level() or "Average"
        teacher.feedback_count = teacher.feedback_set.count()
    
    # Handle case where user is not a Student
    total_feedbacks = 0
    try:
        student = Student.objects.get(user=request.user)
        total_feedbacks = Feedback.objects.filter(student=student).count()
    except Student.DoesNotExist:
        pass
    
    context = {
        'teachers': teachers,
        'total_teachers': teachers.count(),
        'total_feedbacks': total_feedbacks,
    }
    return render(request, 'feedback/dashboard.html', context)


# ---------------------------------
# Subjects & Feedback
# ---------------------------------
@login_required(login_url='login')
def subjects_list(request):
    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        messages.error(request, "You are not registered as a student.")
        return redirect('dashboard')
    
    subjects = Subject.objects.all().select_related('teacher')
    feedback_subjects = Feedback.objects.filter(student=student).values_list('subject_id', flat=True)
    
    for subject in subjects:
        subject.has_feedback = subject.id in feedback_subjects
        subject.teacher_rating = subject.teacher.get_average_rating() if getattr(subject, 'teacher', None) else 0
    
    return render(request, 'feedback/subjects_list.html', {
        'subjects': subjects,
        'total_subjects': subjects.count()
    })


@login_required(login_url='login')
def feedback_form(request, subject_id):
    subject = get_object_or_404(Subject, id=subject_id)
    teacher = getattr(subject, 'teacher', None)
    
    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        messages.error(request, "You are not registered as a student.")
        return redirect('dashboard')
    
    existing_feedback = Feedback.objects.filter(student=student, teacher=teacher).first()
    
    form = FeedbackForm(request.POST or None, instance=existing_feedback)
    if request.method == 'POST' and form.is_valid():
        feedback = form.save(commit=False)
        feedback.student = student
        feedback.teacher = teacher
        feedback.subject = subject
        feedback.save()
        messages.success(request, 'Feedback submitted successfully!')
        return redirect('subjects_list')
    
    return render(request, 'feedback/feedback_form.html', {
        'form': form,
        'subject': subject,
        'teacher': teacher,
        'existing_feedback': existing_feedback
    })


# ---------------------------------
# Teacher Data API
# ---------------------------------
@login_required(login_url='login')
def teacher_data(request):
    teachers = Teacher.objects.all()
    data = []
    
    for teacher in teachers:
        avg_rating = teacher.get_average_rating() or 0
        performance = teacher.get_performance_level() or "Average"
        feedback_count = teacher.feedback_set.count()
        subject_name = teacher.subject.name if getattr(teacher, 'subject', None) else "-"
        
        data.append({
            'name': teacher.name,
            'subject': subject_name,
            'rating': avg_rating,
            'performance': performance,
            'feedbacks': feedback_count,
            'color': get_performance_color(performance)
        })
    
    return JsonResponse({'teachers': data})


# ---------------------------------
# Helper
# ---------------------------------
def get_performance_color(performance):
    colors = {
        'Excellent': '#10b981',
        'Good': '#3b82f6',
        'Average': '#f59e0b',
        'Needs Improvement': '#ef4444'
    }
    return colors.get(performance, '#6b7280')
