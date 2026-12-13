import re

from rest_framework import serializers
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsVet, PasswordChangeNotRequired
from pets.serializers import StrictSerializer

from .models import ClinicContact

PHONE_RE = re.compile(r"^\+?[0-9 ()-]{7,20}$")


class ClinicContactSerializer(StrictSerializer, serializers.Serializer):
    phone_number = serializers.CharField(max_length=32)
    display_message = serializers.CharField(required=False, allow_blank=True, max_length=500)

    def validate_phone_number(self, value):
        if not PHONE_RE.fullmatch(value):
            raise serializers.ValidationError("Enter a valid phone number.")
        return value


def contact_to_dict(contact):
    data = {"phone_number": contact.phone_number if contact else ""}
    if contact and contact.display_message:
        data["display_message"] = contact.display_message
    return data


class ClinicContactView(APIView):
    def get_authenticators(self):
        if self.request.method == "GET":
            return []  # public: a stale token must not break the page
        return super().get_authenticators()

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [IsAuthenticated(), PasswordChangeNotRequired(), IsVet()]

    def get(self, request):
        return Response(contact_to_dict(ClinicContact.objects.first()))

    def patch(self, request):
        serializer = ClinicContactSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        contact = ClinicContact.objects.first() or ClinicContact()
        contact.phone_number = data["phone_number"]
        contact.display_message = data.get("display_message", "")
        contact.save()
        return Response(contact_to_dict(contact))
