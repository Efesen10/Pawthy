from rest_framework.permissions import BasePermission


class IsVet(BasePermission):
    message = "Only veterinarians can perform this action."

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.role == "vet")


class PasswordChangeNotRequired(BasePermission):
    message = "You must change your temporary password before using this function."

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return True  # authentication is checked by the other permission classes
        return not user.must_change_password
