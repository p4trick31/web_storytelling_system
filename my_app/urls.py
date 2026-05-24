from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.user_login, name='user_login'),   # ← Important
    path('logout/', views.user_logout, name='logout'),
    path(
        'admin-dashboard/',
        views.admin_dashboard,
        name='admin_dashboard'
    ),
    path('admin_students/', views.admin_students, name='admin_students'),
    path('admin_stories/', views.admin_stories, name='admin_stories'),
    path('admin_reports/', views.admin_reports, name='admin_reports'),
    path('add-story/', views.add_story, name='add_story'),
    path(
    'edit-story/<int:id>/',
    views.edit_story,
    name='edit_story'
    ),
    path(
    'add-question/<int:story_id>/',
    views.add_question,
    name='add_question'
    ),
    path(
    'update-question/<int:id>/',
    views.update_question,
    name='update_question'
    ),

    path(
        'delete-question/<int:id>/',
        views.delete_question,
        name='delete_question'
    ),
    path(
        'student-signup/',
        views.student_signup,
        name='student_signup'
    ),
    # urls.py

    path(
        'student-login/',
        views.student_login,
        name='student_login'
    ),
    path(
        'student-dashboard/',
        views.student_dashboard,
        name='student_dashboard'
    ),
    path(
        'answer-questions/<int:id>/',
        views.answer_questions,
        name='answer_questions'
    ),
    path(
        'admin-reading-stories/',
        views.admin_reading_stories,
        name='admin_reading_stories'
    ),
    path(
        'create-reading-story/',
        views.create_reading_story,
        name='create_reading_story'
    ),
    path(
        'read-story/<int:id>/',
        views.read_story,
        name='read_story'
    ),
    path(
        'edit-reading-story/<int:id>/',
        views.edit_reading_story,
        name='edit_reading_story'
    ),

    path(
        'delete-reading-story/<int:id>/',
        views.delete_reading_story,
        name='delete_reading_story'
    ),

    path(
        'toggle-reading-story/<int:id>/',
        views.toggle_reading_story,
        name='toggle_reading_story'
    ),
    path(
        'answer-reading-story/<int:story_id>/',
        views.answer_reading_story,
        name='answer_reading_story'
    ),
    path('student-profile/', views.student_profile, name='student_profile'),
    path('my-progress/', views.my_progress, name='my_progress'),


]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)