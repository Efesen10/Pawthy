from django.urls import path

from .views import (
    ChangePasswordView,
    LoginView,
    LogoutView,
    OwnerDetailView,
    OwnerListCreateView,
    OwnerTemporaryPasswordView,
)

urlpatterns = [
    path("auth/login", LoginView.as_view()),
    path("auth/logout", LogoutView.as_view()),
    path("auth/change-password", ChangePasswordView.as_view()),
    path("pet-owners", OwnerListCreateView.as_view()),
    path("pet-owners/<str:owner_id>", OwnerDetailView.as_view()),
    path(
        "pet-owners/<str:owner_id>/temporary-password",
        OwnerTemporaryPasswordView.as_view(),
    ),
]
