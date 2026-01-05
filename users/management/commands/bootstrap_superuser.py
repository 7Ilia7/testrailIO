import os

from django.core.management.base import BaseCommand

from users.models import User


class Command(BaseCommand):
    help = "Create a superuser from environment variables if it doesn't exist."

    def handle(self, *args, **options):
        email = os.getenv("DJANGO_SUPERUSER_EMAIL")
        password = os.getenv("DJANGO_SUPERUSER_PASSWORD")
        if not email or not password:
            self.stdout.write("DJANGO_SUPERUSER_EMAIL or DJANGO_SUPERUSER_PASSWORD not set; skipping.")
            return
        if User.objects.filter(email=email).exists():
            self.stdout.write("Superuser already exists; skipping.")
            return
        User.objects.create_superuser(email=email, password=password)
        self.stdout.write("Superuser created.")
