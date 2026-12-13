import uuid

import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


def seed_schedule(apps, schema_editor):
    apps.get_model("clinic", "WeeklySchedule").objects.using(schema_editor.connection.alias).get_or_create(pk=1)


class Migration(migrations.Migration):
    dependencies = [
        ("clinic", "0001_initial"),
        ("pets", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]
    operations = [
        migrations.CreateModel(
            name="WeeklySchedule",
            fields=[
                ("id", models.PositiveSmallIntegerField(default=1, editable=False, primary_key=True, serialize=False)),
                ("periods", models.JSONField(default=list)),
            ],
        ),
        migrations.CreateModel(
            name="CalendarBlock",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("starts_at", models.DateTimeField()),
                ("ends_at", models.DateTimeField()),
                ("status", models.CharField(max_length=9)),
                ("note", models.TextField(blank=True)),
                ("legacy", models.BooleanField(default=False)),
            ],
        ),
        migrations.CreateModel(
            name="Appointment",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("starts_at", models.DateTimeField()),
                ("ends_at", models.DateTimeField()),
                ("status", models.CharField(default="CONFIRMED", max_length=9)),
                ("visit_reason", models.TextField(blank=True)),
                ("notes", models.TextField(blank=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("owner", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.CreateModel(
            name="AppointmentPet",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("visit_type", models.CharField(blank=True, max_length=20)),
                ("custom_visit_reason", models.TextField(blank=True)),
                ("notes", models.TextField(blank=True)),
                ("appointment", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="pets", to="clinic.appointment")),
                ("pet", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to="pets.pet")),
            ],
        ),
        migrations.AddConstraint(
            model_name="appointmentpet",
            constraint=models.UniqueConstraint(fields=("appointment", "pet"), name="unique_appointment_pet"),
        ),
        migrations.RunPython(seed_schedule, migrations.RunPython.noop),
    ]
