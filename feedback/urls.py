from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('signup/', views.signup, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('subjects/', views.subjects_list, name='subjects_list'),
    path('feedback/<int:subject_id>/', views.feedback_form, name='feedback_form'),
    path('teacher-data/', views.teacher_data, name='teacher_data')

]