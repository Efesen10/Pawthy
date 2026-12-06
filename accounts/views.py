from django.contrib.auth import authenticate
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .permissions import IsVet, PasswordChangeNotRequired
from .serializers import (
    ChangePasswordSerializer,
    LoginSerializer,
    OwnerCreateSerializer,
)
from .services import create_owner


class LoginView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = authenticate(
            request,
            username=serializer.validated_data["login_id"],
            password=serializer.validated_data["password"],
        )
        if user is None:
            return Response(
                {"detail": "Invalid credentials."}, status=status.HTTP_401_UNAUTHORIZED
            )
        token, _ = Token.objects.get_or_create(user=user)
        return Response(
            {
                "token": token.key,
                "role": user.role,
                "owner_id": user.owner_id,
                "must_change_password": user.must_change_password,
            }
        )


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        Token.objects.filter(user=request.user).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]  # allowed even with a temporary password

    def post(self, request):
        serializer = ChangePasswordSerializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        user = request.user
        user.set_password(serializer.validated_data["new_password"])
        user.must_change_password = False
        user.save(update_fields=["password", "must_change_password"])
        Token.objects.filter(user=user).delete()
        token = Token.objects.create(user=user)
        return Response({"token": token.key, "must_change_password": False})


class OwnerCreateView(APIView):
    permission_classes = [IsVet, PasswordChangeNotRequired]

    def post(self, request):
        serializer = OwnerCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        user, temporary_password = create_owner(
            full_name=data["full_name"], phone=data["phone"], email=data["email"]
        )
        return Response(
            {
                "owner_id": user.owner_id,
                "full_name": f"{user.first_name} {user.last_name}".strip(),
                "phone": user.phone,
                "temporary_password": temporary_password,
                "must_change_password": True,
            },
            status=status.HTTP_201_CREATED,
        )
