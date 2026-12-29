from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("home", "0012_khalti_payment_fields"),
    ]

    operations = [
        migrations.RemoveField(
            model_name="esewapaymentorder",
            name="payment_provider",
        ),
        migrations.RemoveField(
            model_name="esewapaymentorder",
            name="khalti_pidx",
        ),
    ]
