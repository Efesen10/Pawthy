import re

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

PHONE_RE = re.compile(r"^\+?[0-9]{7,15}$")


class StrictSerializer(serializers.Serializer):
    """Rejects unknown fields (additionalProperties: false in the OpenAPI contract)."""

    def to_internal_value(self, data):
        if hasattr(data, "keys"):
            unknown = set(data.keys()) - set(self.fields)
            if unknown:
                raise serializers.ValidationError(
                    {name: "Unknown field." for name in sorted(unknown)}
                )
        return super().to_internal_value(data)


class LoginSerializer(StrictSerializer):
    owner_id = serializers.CharField(required=False)
    email = serializers.EmailField(required=False)
    password = serializers.CharField(trim_whitespace=False)

    def validate(self, attrs):
        if bool(attrs.get("owner_id")) == bool(attrs.get("email")):
            raise serializers.ValidationError("Provide exactly one of owner_id or email.")
        return attrs


class ChangePasswordSerializer(StrictSerializer):
    current_password = serializers.CharField(trim_whitespace=False)
    new_password = serializers.CharField(trim_whitespace=False)
    new_password_confirmation = serializers.CharField(trim_whitespace=False)

    def validate(self, attrs):
        user = self.context["request"].user
        if not user.check_password(attrs["current_password"]):
            raise serializers.ValidationError(
                {"current_password": "Current password is incorrect."}
            )
        if attrs["new_password"] != attrs["new_password_confirmation"]:
            raise serializers.ValidationError(
                {"new_password_confirmation": "Confirmation does not match the new password."}
            )
        if attrs["new_password"] == attrs["current_password"]:
            raise serializers.ValidationError(
                {"new_password": "The new password must be different from the current one."}
            )
        try:
            validate_password(attrs["new_password"], user)
        except DjangoValidationError as exc:
            raise serializers.ValidationError({"new_password": list(exc.messages)})
        return attrs


class OwnerAccountSerializer(StrictSerializer):
    full_name = serializers.CharField(max_length=150)
    phone_number = serializers.CharField()
    email = serializers.EmailField(required=False, max_length=254)

    def validate_phone_number(self, value):
        normalized = re.sub(r"[\s\-()]", "", value)
        if not PHONE_RE.fullmatch(normalized):
            raise serializers.ValidationError(
                "Enter 7-15 digits, optionally prefixed by +."
            )
        return normalized


def owner_to_dict(user):
    data = {
        "id": user.owner_id,
        "full_name": user.get_full_name(),
        "phone_number": user.phone,
    }
    if user.email:
        data["email"] = user.email
    return data


def provisioned_to_dict(user, temporary_password):
    return {
        "owner": owner_to_dict(user),
        "temporary_password": temporary_password,
        "shown_once": True,
    }
