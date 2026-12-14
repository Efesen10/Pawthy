from getpass import getpass

from django.core.management.base import BaseCommand, CommandError

from accounts.models import User


class Command(BaseCommand):
    help = "Create a veterinarian account (signs in with email)."

    def add_arguments(self, parser):
        parser.add_argument("email")
        parser.add_argument("--password", default=None)
        parser.add_argument("--phone", default="")

    def handle(self, *args, **options):
        email = options["email"].strip().lower()
        if (
            User.objects.filter(email__iexact=email).exists()
            or User.objects.filter(username__iexact=email).exists()
        ):
            raise CommandError(f"An account with '{email}' already exists.")
        password = options["password"] or getpass("Password: ")
        User.objects.create_user(
            username=email,
            email=email,
            password=password,
            role=User.Role.VET,
            phone=options["phone"],
        )
        self.stdout.write(self.style.SUCCESS(f"Veterinarian '{email}' created."))
