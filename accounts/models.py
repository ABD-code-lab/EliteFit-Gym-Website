from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from django.conf import settings

class UserManager(BaseUserManager):
    def create_user(self, email, password=None, role='member'):
        if not email:
            raise ValueError("Email is required")

        user = self.model(
            email=self.normalize_email(email),
            role=role
        )
        user.set_password(password)
        user.save()
        return user

    def create_superuser(self, email, password):
        user = self.create_user(email, password, role='admin')
        user.is_staff = True
        user.is_superuser = True
        user.save()
        return user


class CustomUser(AbstractBaseUser, PermissionsMixin):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('trainer', 'Trainer'),
        ('member', 'Member'),
    )

    email = models.EmailField(unique=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)

    assigned_trainer = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='members',
        limit_choices_to={'role': 'trainer'}
    )

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    USERNAME_FIELD = 'email'

    objects = UserManager()

    def __str__(self):
        return f"{self.email} - {self.role}"

class Plan (models.Model):
    plan_name = models.CharField(max_length=50)
    plan_price = models.IntegerField()
    manufacture_date = models.DateField(default=None)
    updated_date = models.DateField(default=None)

    def __str__ (self):
        return self.plan_name

class TrainerAttendance (models.Model):
    trainer_email = models.CharField(max_length=100)
    attendance_status = models.CharField(max_length=10)
    date = models.DateField(auto_now_add=True)

    def __str__ (self):
        return self.trainer_email

class MemberAttendance (models.Model):
    member_email = models.CharField(max_length=100)
    attendance_status = models.CharField(max_length=10)
    date = models.DateField(auto_now_add=True)

    def __str__ (self):
        return self.trainer_email
    
class WorkoutPlan(models.Model):
    PLAN_TYPE_CHOICES = (
        ('beginner', 'Beginner'),
        ('fat_loss', 'Fat Loss'),
        ('muscle_gain', 'Muscle Gain'),
        ('strength', 'Strength'),
        ('full_body', 'Full Body'),
        ('advanced', 'Advanced'),
    )
    trainer = models.CharField(max_length=50, default=None)
    member = models.CharField(max_length=50, default=None)
    plan_type = models.CharField(max_length=20, choices=PLAN_TYPE_CHOICES)
    duration_weeks = models.PositiveIntegerField()
    goal = models.TextField()
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
            return f"{self.trainer} ({self.member})"
