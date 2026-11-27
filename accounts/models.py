from django.db import models
from django.contrib.auth.models import User


class Profile(models.Model):

    ROLE_CHOICES = [
        ('student', 'Student'),
        ('mentor', 'Mentor'),
        ('coordinator', 'Coordinator'),
        ('admin', 'Admin'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')
    department = models.CharField(max_length=100, blank=True)
    batch = models.CharField(max_length=50, blank=True)

    def __str__(self):
        return self.user.username


class Submission(models.Model):

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    domain = models.CharField(max_length=100)
    tech_stack = models.CharField(max_length=200)

    student = models.ForeignKey(
        Profile, on_delete=models.CASCADE, related_name='submissions'
    )

    mentor = models.ForeignKey(
        Profile, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='assigned_submissions'
    )

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    project_link = models.URLField(blank=True)

    project_file = models.FileField(
        upload_to='project_files/',
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


class Review(models.Model):

    DECISION_CHOICES = [
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    submission = models.ForeignKey(
        Submission, on_delete=models.CASCADE, related_name='reviews'
    )

    mentor = models.ForeignKey(
        Profile, on_delete=models.CASCADE, related_name='reviews'
    )

    decision = models.CharField(max_length=20, choices=DECISION_CHOICES)
    comment = models.TextField()
    reviewed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.submission.title


class AuditLog(models.Model):

    actor = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True
    )

    action = models.CharField(max_length=100)
    target = models.CharField(max_length=200)
    timestamp = models.DateTimeField(auto_now_add=True)
    metadata = models.TextField(blank=True)

    def __str__(self):
        return self.action


class MentorAssignmentHistory(models.Model):

    submission = models.ForeignKey(
        Submission, on_delete=models.CASCADE,
        related_name='assignment_history'
    )

    previous_mentor = models.ForeignKey(
        Profile, on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='previous_assignments'
    )

    new_mentor = models.ForeignKey(
        Profile, on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='new_assignments'
    )

    changed_by = models.ForeignKey(
        User, on_delete=models.SET_NULL,
        null=True, blank=True
    )

    changed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.submission.title