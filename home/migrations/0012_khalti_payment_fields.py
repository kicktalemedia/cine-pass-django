from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("home", "0011_seathold_and_booking_constraints"),
    ]

    operations = [
        migrations.AddField(
            model_name="esewapaymentorder",
            name="payment_provider",
            field=models.CharField(default="ESEWA", max_length=10),
        ),
        migrations.AddField(
            model_name="esewapaymentorder",
            name="khalti_pidx",
            field=models.CharField(blank=True, db_index=True, max_length=100),
        ),
    ]
