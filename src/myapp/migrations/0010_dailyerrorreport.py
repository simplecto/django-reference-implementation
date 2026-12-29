from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("myapp", "0009_remove_required_2fa_field"),
    ]

    operations = [
        migrations.CreateModel(
            name="DailyErrorReport",
            fields=[
                ("day", models.DateField(primary_key=True, serialize=False)),
                ("error_count", models.PositiveBigIntegerField(editable=False, null=True)),
            ],
        ),
    ]
