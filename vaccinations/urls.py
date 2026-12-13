from django.urls import path

from .views import ReminderListView, VaccinationDetailView, VaccinationListView

urlpatterns = [
    path("pets/<str:pet_id>/vaccinations", VaccinationListView.as_view()),
    path("pets/<str:pet_id>/vaccinations/<str:vaccination_id>", VaccinationDetailView.as_view()),
    path("vaccination-reminders", ReminderListView.as_view()),
]
