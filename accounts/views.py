from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from .forms import RegisterForm, SubmissionForm
from .models import (
    Submission,
    Review,
    AuditLog,
    Profile,
    MentorAssignmentHistory
)


def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = RegisterForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard')

        messages.error(request, 'Invalid username or password')
    else:
        form = AuthenticationForm()

    return render(request, 'accounts/login.html', {'form': form})


@login_required
def dashboard_view(request):
    profile = getattr(request.user, 'profile', None)

    return render(
        request,
        'accounts/dashboard.html',
        {'profile': profile}
    )


@login_required
def submit_project_view(request):
    profile = getattr(request.user, 'profile', None)

    if not profile or profile.role != 'student':
        messages.error(request, 'Only students can submit projects.')
        return redirect('dashboard')

    if request.method == 'POST':
        form = SubmissionForm(request.POST, request.FILES)

        if form.is_valid():
            submission = form.save(commit=False)
            submission.student = profile
            submission.save()

            AuditLog.objects.create(
                actor=request.user,
                action='Project submitted',
                target=submission.title,
                metadata='Student submitted a new project.'
            )

            messages.success(request, 'Project submitted successfully!')
            return redirect('my_projects')
    else:
        form = SubmissionForm()

    return render(
        request,
        'accounts/submit_project.html',
        {'form': form}
    )


@login_required
def my_projects_view(request):
    profile = getattr(request.user, 'profile', None)

    if not profile or profile.role != 'student':
        return redirect('dashboard')

    projects = Submission.objects.filter(student=profile)

    return render(
        request,
        'accounts/my_projects.html',
        {'projects': projects}
    )


@login_required
def mentor_projects_view(request):
    profile = getattr(request.user, 'profile', None)

    if not profile or profile.role != 'mentor':
        messages.error(request, 'Only mentors can view assigned projects.')
        return redirect('dashboard')

    projects = Submission.objects.filter(mentor=profile)

    return render(
        request,
        'accounts/mentor_projects.html',
        {'projects': projects}
    )


@login_required
def review_project_view(request, project_id):
    profile = getattr(request.user, 'profile', None)

    if not profile or profile.role != 'mentor':
        messages.error(request, 'Only mentors can review projects.')
        return redirect('dashboard')

    project = get_object_or_404(
        Submission,
        id=project_id,
        mentor=profile
    )

    if request.method == 'POST':
        decision = request.POST.get('decision')
        comment = request.POST.get('comment', '').strip()

        if decision not in ['approved', 'rejected']:
            messages.error(request, 'Invalid review decision.')

        elif decision == 'rejected' and not comment:
            messages.error(
                request,
                'A comment is required when rejecting a project.'
            )

        else:
            Review.objects.create(
                submission=project,
                mentor=profile,
                decision=decision,
                comment=comment
            )

            project.status = decision
            project.save()

            AuditLog.objects.create(
                actor=request.user,
                action=f'Project {decision}',
                target=project.title,
                metadata=f'Mentor reviewed the project: {comment}'
            )

            messages.success(request, 'Project review submitted!')
            return redirect('mentor_projects')

    return render(
        request,
        'accounts/review_project.html',
        {'project': project}
    )


@login_required
def resubmit_project_view(request, project_id):
    profile = getattr(request.user, 'profile', None)

    if not profile or profile.role != 'student':
        messages.error(request, 'Only students can resubmit projects.')
        return redirect('dashboard')

    project = get_object_or_404(
        Submission,
        id=project_id,
        student=profile,
        status='rejected'
    )

    if request.method == 'POST':
        form = SubmissionForm(
            request.POST,
            request.FILES,
            instance=project
        )

        if form.is_valid():
            submission = form.save(commit=False)
            submission.status = 'pending'
            submission.save()

            AuditLog.objects.create(
                actor=request.user,
                action='Project resubmitted',
                target=submission.title,
                metadata='Student resubmitted the project after mentor feedback.'
            )

            messages.success(
                request,
                'Project resubmitted successfully!'
            )
            return redirect('my_projects')
    else:
        form = SubmissionForm(instance=project)

    return render(
        request,
        'accounts/submit_project.html',
        {'form': form}
    )


@login_required
def coordinator_assignments_view(request):
    profile = getattr(request.user, 'profile', None)

    if not profile or profile.role != 'coordinator':
        messages.error(request, 'Only coordinators can assign mentors.')
        return redirect('dashboard')

    projects = Submission.objects.all()
    mentors = Profile.objects.filter(role='mentor')

    if request.method == 'POST':
        project_id = request.POST.get('project_id')
        mentor_id = request.POST.get('mentor_id')

        project = get_object_or_404(Submission, id=project_id)
        mentor = get_object_or_404(Profile, id=mentor_id, role='mentor')

        previous_mentor = project.mentor

        MentorAssignmentHistory.objects.create(
            submission=project,
            previous_mentor=previous_mentor,
            new_mentor=mentor,
            changed_by=request.user
        )

        project.mentor = mentor
        project.save()

        AuditLog.objects.create(
            actor=request.user,
            action='Mentor assigned',
            target=project.title,
            metadata=f'Mentor assigned: {mentor.user.username}'
        )

        messages.success(request, 'Mentor assigned successfully!')
        return redirect('coordinator_assignments')

    return render(
        request,
        'accounts/coordinator_assignments.html',
        {
            'projects': projects,
            'mentors': mentors
        }
    )


def logout_view(request):
    logout(request)
    return redirect('login')