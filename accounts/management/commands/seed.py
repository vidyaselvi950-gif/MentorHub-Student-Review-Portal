import os

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from accounts.models import Profile


class Command(BaseCommand):
    help = "Create demo admin, coordinator, mentor and student accounts (safe to re-run)."

    def handle(self, *args, **options):
        password = os.environ.get("SEED_PASSWORD")
        if not password:
            self.stdout.write("SEED_PASSWORD not set - skipping seed.")
            return

        accounts = [
            ("admin", "admin", True),
            ("coordinator1", "coordinator", False),
            ("mentor1", "mentor", False),
            ("mentor2", "mentor", False),
            ("student1", "student", False),
        ]

        for username, role, is_super in accounts:
            user, created = User.objects.get_or_create(username=username)
            if created:
                user.set_password(password)
            if is_super:
                user.is_staff = True
                user.is_superuser = True
            user.save()
            Profile.objects.get_or_create(user=user, defaults={"role": role})
            self.stdout.write(f"{'Created' if created else 'Exists'}: {username} ({role})")