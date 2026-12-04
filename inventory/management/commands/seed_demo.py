import os

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model

User = get_user_model()


class Command(BaseCommand):
    help = "Create or update demo users"

    def handle(self, *args, **kwargs):

        demo_users = [
            {
                'username': os.getenv('EVAL_ADMIN_USERNAME'),
                'password': os.getenv('EVAL_ADMIN_PASSWORD'),
                'role': 'ADMIN',
            },
            {
                'username': os.getenv('EVAL_AUDITOR_USERNAME'),
                'password': os.getenv('EVAL_AUDITOR_PASSWORD'),
                'role': 'AUDITOR',
            },
            {
                'username': os.getenv('EVAL_TECHNICIAN_USERNAME'),
                'password': os.getenv('EVAL_TECHNICIAN_PASSWORD'),
                'role': 'TECHNICIAN',
            },
        ]

        for user_data in demo_users:

            username = user_data['username']
            password = user_data['password']
            role = user_data['role']

            if not username or not password:
                raise CommandError(
                    f"Missing environment variables for {role}"
                )

            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'role': role,
                    'is_active': True,
                    'is_staff': role == 'ADMIN',
                }
            )

            user.role = role
            user.is_active = True
            user.is_staff = role == 'ADMIN'
            user.set_password(password)
            user.save()

            action = "Created" if created else "Updated"

            self.stdout.write(
                self.style.SUCCESS(
                    f"{action} {role}: {username}"
                )
            )

        self.stdout.write(
            self.style.SUCCESS("Demo users setup completed!")
        )