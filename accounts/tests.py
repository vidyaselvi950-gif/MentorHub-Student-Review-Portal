from django.test import TestCase
from django.contrib.auth.models import User
from .models import Profile, Submission


class MentorHubAuthorizationTests(TestCase):

    def setUp(self):
        self.student = User.objects.create_user(
            username='student_test',
            password='testpass123'
        )
        self.mentor = User.objects.create_user(
            username='mentor_test',
            password='testpass123'
        )
        self.coordinator = User.objects.create_user(
            username='coordinator_test',
            password='testpass123'
        )

        self.student_profile = Profile.objects.create(
            user=self.student,
            role='student'
        )
        self.mentor_profile = Profile.objects.create(
            user=self.mentor,
            role='mentor'
        )
        self.coordinator_profile = Profile.objects.create(
            user=self.coordinator,
            role='coordinator'
        )

        self.project = Submission.objects.create(
            title='Test Project',
            description='Testing authorization',
            domain='Web Development',
            tech_stack='Python Django',
            student=self.student_profile,
            mentor=self.mentor_profile,
            status='rejected'
        )

    def check_login_required(self, url):
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response.url)

    def check_role_blocked(self, url):
        response = self.client.get(url)
        self.assertRedirects(response, '/dashboard/')

    # Unauthenticated access tests (7)

    def test_01_dashboard_requires_login(self):
        self.check_login_required('/dashboard/')

    def test_02_submit_requires_login(self):
        self.check_login_required('/submit-project/')

    def test_03_my_projects_requires_login(self):
        self.check_login_required('/my-projects/')

    def test_04_mentor_projects_requires_login(self):
        self.check_login_required('/mentor-projects/')

    def test_05_review_requires_login(self):
        self.check_login_required(
            f'/review-project/{self.project.id}/'
        )

    def test_06_resubmit_requires_login(self):
        self.check_login_required(
            f'/resubmit-project/{self.project.id}/'
        )

    def test_07_coordinator_page_requires_login(self):
        self.check_login_required('/coordinator-assignments/')

    # Student access tests (3)

    def test_08_student_cannot_view_mentor_projects(self):
        self.client.force_login(self.student)
        self.check_role_blocked('/mentor-projects/')

    def test_09_student_cannot_assign_mentors(self):
        self.client.force_login(self.student)
        self.check_role_blocked('/coordinator-assignments/')

    def test_10_student_cannot_review_projects(self):
        self.client.force_login(self.student)
        self.check_role_blocked(
            f'/review-project/{self.project.id}/'
        )

    # Mentor access tests (3)

    def test_11_mentor_cannot_submit_projects(self):
        self.client.force_login(self.mentor)
        self.check_role_blocked('/submit-project/')

    def test_12_mentor_cannot_view_student_projects_page(self):
        self.client.force_login(self.mentor)
        self.check_role_blocked('/my-projects/')

    def test_13_mentor_cannot_assign_mentors(self):
        self.client.force_login(self.mentor)
        self.check_role_blocked('/coordinator-assignments/')

    # Coordinator access tests (3)

    def test_14_coordinator_cannot_submit_projects(self):
        self.client.force_login(self.coordinator)
        self.check_role_blocked('/submit-project/')

    def test_15_coordinator_cannot_view_mentor_projects(self):
        self.client.force_login(self.coordinator)
        self.check_role_blocked('/mentor-projects/')

    def test_16_coordinator_cannot_review_projects(self):
        self.client.force_login(self.coordinator)
        self.check_role_blocked(
            f'/review-project/{self.project.id}/'
        )