from django.urls import path

from .views import ClinicContactView

urlpatterns = [
    path("clinic/contact", ClinicContactView.as_view()),
]
