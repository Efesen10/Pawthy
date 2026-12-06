from getpass import getpass

from django.core.management.base import BaseCommand, CommandError

from accounts.models import User


class Command(BaseCommand):
    help = "Create a veterinarian account."

    def add_arguments(self, parser):
        parser.add_argument("username")
        parser.add_argument("--password", default=None)
        parser.add_argument("--phone", default="")

    def handle(self, *args, **options):
        username = options["username"]
        if User.objects.filter(username=username).exists():
            raise CommandError(f"User '{username}' already exists.")
        password = options["password"] or getpass("Password: ")
        User.objects.create_user(
            username=username,
            password=password,
            role=User.Role.VET,
            phone=options["phone"],
        )
        self.stdout.write(self.style.SUCCESS(f"Veterinarian '{username}' created."))
