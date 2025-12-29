from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),  # Home page 
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('contact/', views.contact, name='contact'),

    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('trainer-dashboard/', views.trainer_dashboard, name='trainer_dashboard'),
    path('member-dashboard/', views.member_dashboard, name='member_dashboard'),

    path('assign-trainer/', views.Assign_trainer, name='assign_trainer'),
    path('trainer-member-list/', views.trainer_member_list, name='trainer_member_list'),

    path('add-plan/', views.add_plan, name='add_plan'),
    path('list-plans/', views.list_plans, name='list_plans'),
    path('delete-plan/<int:plan_id>/', views.delete_plan, name='delete_plan'),
    path('update-plan/<int:plan_id>/', views.update_plan, name='update_plan'),

    path('mark-trainer-attendance/', views.MarkTrainerAttendance, name='mark-trainer-attendance'),
    path('view-trainer-attendance/', views.ViewTrainerAttendance, name='view-trainer-attendance'),

    path('profile-update/', views.profile_update, name='profile_update'),

    path('coming-soon/', views.ComingSoon, name='coming-soon'),

    # =============================================================================================================================

    path('my-members/',views.my_assigned_members,name='my_assigned_members'),
    path('coming-soon-for-trainers/', views.ComingSooonForTrainer, name='coming-soon-for-trainers'),

    path('bmi-calculator/', views.BMICalculator, name='bmi-calculator'),

    path('mark-member-attendance/', views.MarkMemberAttendance, name='mark-member-attendance'),
    path('view-member-attendance/', views.ViewMemberAttendance, name='view-member-attendance'),

    path('change-password/',views.change_password,name='change_password'),

    path('workout-plan/',views.workout_plan_create_list,name='workout_plan'),

    # =============================================================================================================================

    path('member-update-password/', views.member_update_password, name='member_update_password'),

    path('assigned-trainer/', views.member_assigned_trainer, name='member_assigned_trainer'),

    path('member-workout-plans/', views.member_workout_plans, name='member_workout_plans'),

    path('member-coming-soon/', views.member_coming_soon, name='member-coming-soon'),

    path('member-attendance-list/', views.member_attendance_list, name='member_attendance_list'),
]
