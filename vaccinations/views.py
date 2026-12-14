import uuid

from django.utils import timezone
from rest_framework import status
from rest_framework.exceptions import NotFound, ParseError
from rest_framework.response import Response

from accounts.models import User
from pets.catalogues import CLINIC_TZ
from pets.views import ProtectedView, accessible_pets, get_pet, page

from .models import Vaccination
from .serializers import (
    ReminderSerializer,
    VaccinationInputSerializer,
    VaccinationSerializer,
)
from .services import (
    REMINDER_STATUSES,
    create_vaccination,
    reminder_filter,
    update_vaccination,
)


class VaccinationListView(ProtectedView):
    write_roles = (User.Role.VET,)

    def get(self, request, pet_id):
        pet = get_pet(request.user, pet_id)
        qs = Vaccination.objects.filter(pet=pet)
        return page(qs, request, VaccinationSerializer, "administration_date")

    def post(self, request, pet_id):
        pet = get_pet(request.user, pet_id)
        serializer = VaccinationInputSerializer(data=request.data, context={"pet": pet})
        serializer.is_valid(raise_exception=True)
        vaccination = create_vaccination(
            pet=pet, veterinarian=request.user, data=serializer.validated_data
        )
        return Response(
            VaccinationSerializer(vaccination).data, status=status.HTTP_201_CREATED
        )


class VaccinationDetailView(ProtectedView):
    write_roles = (User.Role.VET,)

    def patch(self, request, pet_id, vaccination_id):
        pet = get_pet(request.user, pet_id)
        try:
            key = uuid.UUID(str(vaccination_id))
        except (TypeError, ValueError, AttributeError):
            raise NotFound()
        vaccination = Vaccination.objects.filter(pk=key, pet=pet).first()
        if vaccination is None:
            raise NotFound()
        serializer = VaccinationInputSerializer(
            vaccination, data=request.data, partial=True, context={"pet": pet}
        )
        serializer.is_valid(raise_exception=True)
        update_vaccination(vaccination, serializer.validated_data)
        return Response(VaccinationSerializer(vaccination).data)


class ReminderListView(ProtectedView):
    def get(self, request):
        today = timezone.localdate(timezone=CLINIC_TZ)
        qs = (
            Vaccination.objects.filter(pet__in=accessible_pets(request.user).values("pk"))
            .exclude(reminder_state="")
            .select_related("pet__owner")
        )
        raw_pet = request.query_params.get("pet_id")
        if raw_pet is not None:
            try:
                qs = qs.filter(pet_id=uuid.UUID(raw_pet))
            except ValueError:
                raise ParseError("pet_id must be a valid ID.")
        wanted = request.query_params.get("status")
        if wanted is not None and wanted not in REMINDER_STATUSES:
            raise ParseError("Invalid status.")
        qs = qs.filter(reminder_filter(wanted, today))
        return page(qs, request, ReminderSerializer, "reminder_due_date")


class VaccineCatalogueView(ProtectedView):
    def get(self, request, species_code):
        if species_code not in ("CAT", "DOG", "OTHER"):
            raise NotFound()
        names = ["Rabies vaccine"] if species_code in ("CAT", "DOG") else []
        return Response([{"name": name, "species_code": species_code} for name in names])
