from django.db import migrations

# Units per 1 USD. Indicative rates: update anytime in /admin/ -> Currencies.
RATES = [
    ("USD", "US Dollar", "$", "1"), ("INR", "Indian Rupee", "₹", "88.000000"),
    ("EUR", "Euro", "€", "0.860000"), ("GBP", "British Pound", "£", "0.760000"),
    ("JPY", "Japanese Yen", "¥", "155.000000"), ("AUD", "Australian Dollar", "A$", "1.530000"),
    ("CAD", "Canadian Dollar", "C$", "1.400000"), ("SGD", "Singapore Dollar", "S$", "1.300000"),
    ("AED", "UAE Dirham", "د.إ", "3.672500"), ("CNY", "Chinese Yuan", "CN¥", "7.100000"),
]

def seed(apps, schema_editor):
    Currency = apps.get_model("tracker", "Currency")
    for code, name, sym, rate in RATES:
        Currency.objects.update_or_create(code=code, defaults={"name": name, "symbol": sym, "rate_per_usd": rate})

class Migration(migrations.Migration):
    dependencies = [("tracker", "0001_initial")]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
