from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('submit-project/', views.submit_project_view, name='submit_project'),
    path('my-projects/', views.my_projects_view, name='my_projects'),
    path('mentor-projects/', views.mentor_projects_view, name='mentor_projects'),
    path('review-project/<int:project_id>/', views.review_project_view, name='review_project'),
    path('resubmit-project/<int:project_id>/', views.resubmit_project_view, name='resubmit_project'),
    path('coordinator-assignments/', views.coordinator_assignments_view, name='coordinator_assignments'),
    path('logout/', views.logout_view, name='logout'),
]