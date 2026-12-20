
import os

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model


class Command(BaseCommand):
    help = "Create or update the production administrator account."

    def handle(self, *args, **options):
        User = get_user_model()

        email = os.environ.get("DJANGO_ADMIN_EMAIL", "").strip().lower()
        password = os.environ.get("DJANGO_ADMIN_PASSWORD", "")
        first_name = os.environ.get("DJANGO_ADMIN_FIRST_NAME", "System")
        last_name = os.environ.get("DJANGO_ADMIN_LAST_NAME", "Administrator")

        if not email or not password:
            raise CommandError(
                "DJANGO_ADMIN_EMAIL and DJANGO_ADMIN_PASSWORD must be configured."
            )

        if len(password) < 12:
            raise CommandError("Admin password must contain at least 12 characters.")

        user = User.objects.filter(email=email).first()

        if user is None:
            User.objects.create_superuser(
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
            )
            self.stdout.write(
                self.style.SUCCESS(f"Administrator created: {email}")
            )
        else:
            user.first_name = first_name
            user.last_name = last_name
            user.role = "admin"
            user.is_staff = True
            user.is_superuser = True
            user.is_active = True
            user.set_password(password)
            user.save()

            self.stdout.write(
                self.style.SUCCESS(f"Administrator password and account updated: {email}")
            )
