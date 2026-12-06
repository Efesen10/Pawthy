import secrets

from django.db import IntegrityError, transaction

from .models import User

_PASSWORD_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789"


def generate_owner_id():
    for _ in range(20):
        candidate = f"OWN-{secrets.randbelow(1_000_000):06d}"
        if not User.objects.filter(owner_id=candidate).exists():
            return candidate
    raise RuntimeError("Could not generate a unique Owner ID.")


def generate_temporary_password(length=12):
    return "".join(secrets.choice(_PASSWORD_ALPHABET) for _ in range(length))


def create_owner(*, full_name, phone, email=""):
    """Create a pet owner account. Returns (user, plaintext temporary password)."""
    temporary_password = generate_temporary_password()
    first_name, _, last_name = full_name.strip().partition(" ")
    for _ in range(5):
        owner_id = generate_owner_id()
        try:
            with transaction.atomic():
                user = User.objects.create_user(
                    username=owner_id,
                    password=temporary_password,
                    email=email,
                    first_name=first_name,
                    last_name=last_name,
                    role=User.Role.OWNER,
                    owner_id=owner_id,
                    phone=phone,
                    must_change_password=True,
                )
            return user, temporary_password
        except IntegrityError:
            continue
    raise RuntimeError("Could not create owner account.")
