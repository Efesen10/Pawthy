from datetime import timedelta

from django.conf import settings
from django.utils import timezone
from rest_framework import exceptions
from rest_framework.authentication import TokenAuthentication


class BearerTokenAuthentication(TokenAuthentication):
    keyword = "Bearer"

    def authenticate_credentials(self, key):
        user, token = super().authenticate_credentials(key)
        lifetime = timedelta(seconds=settings.TOKEN_LIFETIME_SECONDS)
        if timezone.now() - token.created > lifetime:
            token.delete()
            raise exceptions.AuthenticationFailed("Token expired.")
        return user, token
