from rest_framework.permissions import BasePermission


class IsVet(BasePermission):
    message = "Your role does not allow this operation."

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.role == "vet")


class PasswordChangeNotRequired(BasePermission):
    message = "Change the temporary password before using the application."
    code = "password_change_required"

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return True  # authentication itself is checked by IsAuthenticated
        return not user.must_change_password
