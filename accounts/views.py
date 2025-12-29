from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from .models import CustomUser, TrainerAttendance, MemberAttendance, WorkoutPlan
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.contrib.auth import update_session_auth_hash
from django.contrib import messages
from .models import Plan
from django.utils.timezone import now
from django.utils import timezone
from datetime import date

def home(request):
    return render(request, 'accounts/home.html')

def contact(request):
    return render(request, 'accounts/contact.html')

def register(request):
    if request.method == 'POST':
        email = request.POST['email']
        password = request.POST['password']
        role = request.POST['role']

        CustomUser.objects.create_user(
            email=email,
            password=password,
            role=role
        )
        return redirect('login')

    return render(request, 'accounts/register.html')


def user_login(request):
    if request.method == 'POST':
        email = request.POST['email']
        password = request.POST['password']

        user = authenticate(request, email=email, password=password)

        if user:
            login(request, user)
            if user.role == 'admin':
                return redirect('admin_dashboard')
            elif user.role == 'trainer':
                return redirect('trainer_dashboard')
            else:
                return redirect('member_dashboard')

    return render(request, 'accounts/login.html')


@login_required
def admin_dashboard(request):
    total_members = CustomUser.objects.filter(role='member').count()
    total_trainers = CustomUser.objects.filter(role='trainer').count()
    today = timezone.localdate()
    trainers_present = TrainerAttendance.objects.filter(
        date=today,
        attendance_status='Present'
    ).count()
    return render(request, 'accounts/dashboard_admin.html', {'total_members' : total_members, 'total_trainers' : total_trainers, 'trainers_present': trainers_present})


@login_required
def trainer_dashboard(request):
    members = CustomUser.objects.filter(
        role='member',
        assigned_trainer=request.user
    ).count()
    member_attendance_records = MemberAttendance.objects.all().count()
    today = timezone.localdate()
    members_present = MemberAttendance.objects.filter(
        date=today,
        attendance_status='present'
    ).count()
    total_plans = WorkoutPlan.objects.all().count()
    top_performers = CustomUser.objects.filter(role='member')[:3]
    performers = CustomUser.objects.filter(role='member')[:4]
    today_plans = WorkoutPlan.objects.filter(created_at__date=now().date())[:5]

    return render(request, 'accounts/dashboard_trainer.html', {'members' : members, 'member_attendance_records' : member_attendance_records, 'members_present' : members_present, 'total_plans' : total_plans, 'top_performers' : top_performers, 'performers' : performers, 'today_plans' : today_plans})


@login_required
def member_dashboard(request):
    if request.user.role != 'member':
        return redirect('login')

    trainer = request.user.assigned_trainer
    count_workout_plans = WorkoutPlan.objects.filter(member=request.user.email).count()
    members_attendance_records_count = MemberAttendance.objects.filter(
        member_email=request.user.email
    ).order_by('-date').count()
    username_member = request.user.email
    return render(request, 'accounts/dashboard_member.html', {'trainer': trainer, 'count_workout_plans' : count_workout_plans, 'members_attendance_records_count' : members_attendance_records_count, 'username_member' : username_member})


def user_logout(request):
    logout(request)
    return redirect('login')

def Assign_trainer(request):
    members = CustomUser.objects.filter(role='member')
    trainers = CustomUser.objects.filter(role='trainer')

    if request.method == 'POST':
        member_id = request.POST.get('member_id')
        trainer_id = request.POST.get('trainer_id')

        member = CustomUser.objects.get(id=member_id, role='member')
        trainer = CustomUser.objects.get(id=trainer_id, role='trainer')

        member.assigned_trainer = trainer
        member.save()

        return redirect('trainer_member_list')  # create this URL

    return render(request, 'admin/assign_trainer.html', {
        'total_members': members,
        'total_trainers': trainers
    })

def trainer_member_list(request):
    members = CustomUser.objects.filter(
        role='member',
        assigned_trainer__isnull=False
    ).select_related('assigned_trainer')

    return render(request, 'admin/trainer_member_list.html', {
        'members': members
    })

def add_plan(request):
    if request.method == 'POST':
        plan_name = request.POST.get('plan_name')
        plan_price = request.POST.get('plan_price')
        manufacture_date = request.POST.get('manufacture_date')
        updated_date = request.POST.get('updated_date')

        Plan.objects.create(
            plan_name=plan_name,
            plan_price=plan_price,
            manufacture_date=manufacture_date,
            updated_date=updated_date
        )

        return render(request, 'admin/list_plans.html', {'success': 'Plan added successfully!'})

    return render(request, 'admin/add_plan.html')

def list_plans(request):
    plans = Plan.objects.all()  # fetch all plans from DB
    return render(request, 'admin/list_plans.html', {'plans': plans})

def delete_plan(request, plan_id):
    plan = get_object_or_404(Plan, id=plan_id)
    plan.delete()
    return redirect('list_plans')  # redirect back to list

def update_plan(request, plan_id):
    plan = get_object_or_404(Plan, id=plan_id)

    if request.method == 'POST':
        plan.plan_name = request.POST.get('plan_name')
        plan.plan_price = request.POST.get('plan_price')
        plan.manufacture_date = request.POST.get('manufacture_date')
        plan.updated_date = request.POST.get('updated_date')
        plan.save()
        return redirect('list_plans')

    return render(request, 'admin/update_plan.html', {'plan': plan})

def MarkTrainerAttendance (request):
    trainers = CustomUser.objects.filter(role='trainer')

    if request.method == 'POST':
        trainer_email = request.POST.get('trainer_id')
        attendance_status = request.POST.get('attendance_status')

        x = TrainerAttendance.objects.create(trainer_email=trainer_email, attendance_status=attendance_status)
        x.save()

    return render (request, 'admin/mark_trainer_attendance.html', {'trainers' : trainers})

def ViewTrainerAttendance (request):
    trainer_attendance_records = TrainerAttendance.objects.all()
    return render (request, 'admin/view_trainer_attendance.html', {'trainer_attendance_records' : trainer_attendance_records})

def profile_update(request):
    user = request.user

    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')

        # Update email
        if email:
            user.email = email

        # Update password
        if password and password == password2:
            user.set_password(password)
            update_session_auth_hash(request, user)  # Keep user logged in after password change
        elif password and password != password2:
            messages.error(request, "Passwords do not match")
            return redirect('profile_update')

        user.save()
        messages.success(request, "Profile updated successfully")
        return redirect('profile_update')

    return render(request, 'admin/profile_update.html', {'user': user})

def ComingSoon (request):
    return render (request, 'admin/coming_soon.html')

# =====================================================================================================================================
# ====================================================== Trainer ======================================================================
# =====================================================================================================================================

@login_required
def my_assigned_members(request):
    # Only trainers allowed
    if request.user.role != 'trainer':
        return HttpResponseForbidden("Access denied")

    # Fetch members assigned to this trainer
    members = CustomUser.objects.filter(
        role='member',
        assigned_trainer=request.user
    )

    return render(
        request,
        'trainer/my_members.html',
        {'members': members}
    )

def ComingSooonForTrainer (request):
    return render (request, 'trainer/coming_soon.html')

def BMICalculator (request):
    return render (request, 'trainer/bmi_calculator.html')

def MarkMemberAttendance (request):
    members = CustomUser.objects.filter(role='member')

    if request.method == 'POST':
        member_email = request.POST.get('member_id')
        attendance_status = request.POST.get('attendance_status')

        x = MemberAttendance.objects.create(member_email=member_email, attendance_status=attendance_status)
        x.save()

    return render (request, 'trainer/mark_member_attendance.html', {'members' : members})

def ViewMemberAttendance (request):
    member_attendance_records = MemberAttendance.objects.all()
    return render (request, 'trainer/view_member_attendance.html', {'member_attendance_records' : member_attendance_records})

@login_required
def change_password(request):
    if request.method == 'POST':
        old_password = request.POST.get('old_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        user = request.user

        # Check old password
        if not user.check_password(old_password):
            messages.error(request, 'Old password is incorrect')
            return redirect('change_password')

        # Check new password match
        if new_password != confirm_password:
            messages.error(request, 'New passwords do not match')
            return redirect('change_password')

        # Set new password
        user.set_password(new_password)
        user.save()

        # Keep user logged in
        update_session_auth_hash(request, user)

        messages.success(request, 'Password updated successfully')
        return redirect('change_password')

    return render(request, 'trainer/change_password.html')

def workout_plan_create_list(request):
    plans = WorkoutPlan.objects.all().order_by('-created_at')

    if request.method == 'POST':
        trainer = request.POST.get('trainer')
        member = request.POST.get('member')
        plan_type = request.POST.get('plan_type')
        duration_weeks = request.POST.get('duration_weeks')
        goal = request.POST.get('goal')
        notes = request.POST.get('notes')

        WorkoutPlan.objects.create(
            trainer=trainer,
            member=member,
            plan_type=plan_type,
            duration_weeks=duration_weeks,
            goal=goal,
            notes=notes
        )

        return redirect('workout_plan')

    return render(
        request,
        'trainer/workout_plan.html',
        {'plans': plans}
    )

# =====================================================================================================================================
# ====================================================== Member ======================================================================
# =====================================================================================================================================

@login_required
def member_update_password(request):
    # ensure only member can access
    if request.user.role != 'member':
        messages.error(request, "Unauthorized access.")
        return redirect('login')

    if request.method == 'POST':
        old_password = request.POST.get('old_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        user = request.user

        if not user.check_password(old_password):
            messages.error(request, "Old password is incorrect.")
        elif new_password != confirm_password:
            messages.error(request, "Passwords do not match.")
        else:
            user.set_password(new_password)
            user.save()
            messages.success(request, "Password updated successfully. Please login again.")
            return redirect('login')

    return render(request, 'member/member_update_password.html')

def member_assigned_trainer(request):
    # allow only member
    if request.user.role != 'member':
        return redirect('login')

    trainer = request.user.assigned_trainer  # may be None

    return render(
        request,
        'member/member_assigned_trainer.html',
        {'trainer': trainer}
    )

def member_workout_plans(request):
    if request.user.role != 'member':
        return redirect('login')

    # member email stored as string in model
    plans = WorkoutPlan.objects.filter(member=request.user.email)

    return render(
        request,
        'member/member_workout_plans.html',
        {'plans': plans}
    )

def member_coming_soon (request):
    return render (request, 'member/coming_soon.html')

def member_attendance_list(request):
    if request.user.role != 'member':
        return redirect('login')

    attendance_records = MemberAttendance.objects.filter(
        member_email=request.user.email
    ).order_by('-date')

    present_records = MemberAttendance.objects.filter(
        member_email=request.user.email,
        attendance_status = 'present'
    ).count()

    absent_records = MemberAttendance.objects.filter(
        member_email=request.user.email,
        attendance_status = 'absent'
    ).count()

    return render(
        request,
        'member/member_attendance_list.html',
        {'attendance_records': attendance_records, 'present_records' : present_records, 'absent_records' : absent_records}
    )