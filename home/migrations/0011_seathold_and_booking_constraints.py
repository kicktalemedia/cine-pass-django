# Generated for database-enforced eSewa seat reservations.
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("home", "0010_esewapaymentorder"),
    ]

    operations = [
        migrations.AddConstraint(
            model_name="booking",
            constraint=models.UniqueConstraint(
                fields=("movie", "showtime", "seat_number"),
                name="unique_confirmed_movie_showtime_seat",
            ),
        ),
        migrations.AlterField(
            model_name="esewapaymentorder",
            name="status",
            field=models.CharField(
                choices=[
                    ("PENDING", "Pending"),
                    ("PAID", "Paid"),
                    ("FAILED", "Failed"),
                    ("CONFLICT", "Payment received but seat conflict needs review"),
                ],
                default="PENDING",
                max_length=10,
            ),
        ),
        migrations.CreateModel(
            name="SeatHold",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("showtime", models.CharField(max_length=20)),
                ("seat_number", models.CharField(max_length=10)),
                ("expires_at", models.DateTimeField()),
                ("movie", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="home.movie")),
                ("order", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="seat_holds", to="home.esewapaymentorder")),
            ],
            options={
                "constraints": [
                    models.UniqueConstraint(
                        fields=("movie", "showtime", "seat_number"),
                        name="unique_active_seat_hold",
                    ),
                ],
            },
        ),
    ]
