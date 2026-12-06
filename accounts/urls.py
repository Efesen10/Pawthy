from django.urls import path

from .views import ChangePasswordView, LoginView, LogoutView, OwnerCreateView

urlpatterns = [
    path("auth/login/", LoginView.as_view()),
    path("auth/logout/", LogoutView.as_view()),
    path("auth/change-password/", ChangePasswordView.as_view()),
    path("owners/", OwnerCreateView.as_view()),
]
