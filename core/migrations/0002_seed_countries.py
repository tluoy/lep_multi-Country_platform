from django.db import migrations


def seed_countries(apps, schema_editor):
    Country = apps.get_model("core", "Country")
    CountryConfiguration = apps.get_model("core", "CountryConfiguration")
    for code, name, slug in [
        ("WES", "Westeros", "westeros"),
        ("ESS", "Essos", "essos"),
        ("ULT", "Ulthos", "ulthos"),
    ]:
        country, _ = Country.objects.get_or_create(
            code=code,
            defaults={"name": name, "slug": slug, "is_active": True},
        )
        CountryConfiguration.objects.get_or_create(country=country)


class Migration(migrations.Migration):
    dependencies = [("core", "0001_initial")]
    operations = [
        migrations.RunPython(seed_countries, migrations.RunPython.noop),
    ]
