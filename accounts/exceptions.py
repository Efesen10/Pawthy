from django.core.exceptions import PermissionDenied as DjangoPermissionDenied
from django.http import Http404
from rest_framework import exceptions, status
from rest_framework.response import Response
from rest_framework.views import set_rollback

PROBLEM_CONTENT_TYPE = "application/problem+json"


class EmailAlreadyExists(exceptions.APIException):
    status_code = status.HTTP_409_CONFLICT
    default_detail = "An account with this email already exists."
    default_code = "email_already_exists"


def _flatten(detail, field=""):
    if isinstance(detail, dict):
        out = []
        for key, value in detail.items():
            out.extend(_flatten(value, f"{field}.{key}" if field else str(key)))
        return out
    if isinstance(detail, (list, tuple)):
        out = []
        for item in detail:
            out.extend(_flatten(item, field))
        return out
    return [
        {
            "field": field or "non_field_errors",
            "code": str(getattr(detail, "code", "invalid")).upper(),
            "message": str(detail),
        }
    ]


def problem_exception_handler(exc, context):
    if isinstance(exc, Http404):
        exc = exceptions.NotFound()
    elif isinstance(exc, DjangoPermissionDenied):
        exc = exceptions.PermissionDenied()
    if not isinstance(exc, exceptions.APIException):
        return None

    headers = {}
    errors = None

    if isinstance(exc, (exceptions.NotAuthenticated, exceptions.AuthenticationFailed)):
        status_code, code = 401, "UNAUTHORIZED"
        title = "Missing or invalid authentication"
        detail = "Missing or invalid authentication."
        # The web client shows a "session expired" message for this exact text.
        if str(exc.detail) == "Token expired.":
            detail = "Token expired."
        headers["WWW-Authenticate"] = "Bearer"
    elif isinstance(exc, exceptions.Throttled):
        status_code, code = 429, "TOO_MANY_REQUESTS"
        title = "Too many requests"
        detail = "Too many failed attempts. Try again later."
        if exc.wait:
            headers["Retry-After"] = str(int(exc.wait))
    elif isinstance(exc, exceptions.PermissionDenied):
        status_code = 403
        if getattr(exc.detail, "code", None) == "password_change_required":
            code, title = "PASSWORD_CHANGE_REQUIRED", "Password change required"
        else:
            code, title = "FORBIDDEN", "Forbidden"
        detail = str(exc.detail)
    elif isinstance(exc, exceptions.NotFound):
        status_code, code = 404, "NOT_FOUND"
        title = "Resource not found"
        detail = "Resource not found or not visible to current user."
    elif isinstance(exc, exceptions.ValidationError):
        status_code, code = 422, "VALIDATION_ERROR"
        title = "Request validation failed"
        detail = "One or more fields are invalid."
        errors = _flatten(exc.detail)
    elif isinstance(exc, EmailAlreadyExists):
        status_code, code = 409, "EMAIL_ALREADY_EXISTS"
        title = "Email already exists"
        detail = str(exc.detail)
    elif exc.status_code == 409:
        status_code, code = 409, str(getattr(exc.detail, "code", "conflict")).upper()
        title = "Conflict"
        detail = str(exc.detail)
    else:
        status_code, code = exc.status_code, "BAD_REQUEST"
        title = "Bad request"
        detail = str(exc.detail)

    body = {"title": title, "status": status_code, "code": code, "detail": detail}
    if errors:
        body["errors"] = errors
    set_rollback()
    return Response(
        body,
        status=status_code,
        headers=headers,
        content_type=PROBLEM_CONTENT_TYPE,
        exception=True,
    )
