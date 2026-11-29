from decimal import Decimal, ROUND_HALF_UP
from django.conf import settings
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver

TWO = Decimal("0.01")


class Currency(models.Model):
    """Exchange rate is stored as units of this currency per 1 USD (the pivot)."""
    code = models.CharField(max_length=3, primary_key=True)
    name = models.CharField(max_length=40)
    symbol = models.CharField(max_length=4)
    rate_per_usd = models.DecimalField(max_digits=14, decimal_places=6)

    class Meta:
        verbose_name_plural = "currencies"
        ordering = ["code"]

    def __str__(self):
        return f"{self.code} ({self.symbol})"


def convert(amount, src, dst):
    """Convert amount from currency src to dst via the USD pivot."""
    if src_id(src) == src_id(dst):
        return Decimal(amount)
    usd = Decimal(amount) / src.rate_per_usd
    return (usd * dst.rate_per_usd)


def src_id(c):
    return c.pk


class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    bio = models.CharField(max_length=160, blank=True)
    is_public = models.BooleanField("Public profile", default=False,
                                    help_text="Public profiles show your summary and transactions to other signed-in users.")
    preferred_currency = models.ForeignKey(Currency, on_delete=models.PROTECT, default="INR", related_name="+")

    def __str__(self):
        return f"Profile of {self.user}"


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.get_or_create(user=instance)
        for name, icon, color in DEFAULT_CATEGORIES:
            Category.objects.get_or_create(user=instance, name=name, defaults={"icon": icon, "color": color})


DEFAULT_CATEGORIES = [
    ("Food", "🍔", "#f97316"), ("Transport", "🚌", "#0ea5e9"), ("Rent & Bills", "🏠", "#8b5cf6"),
    ("Shopping", "🛍️", "#ec4899"), ("Health", "💊", "#10b981"), ("Entertainment", "🎬", "#eab308"),
    ("Education", "📚", "#6366f1"), ("Salary", "💼", "#14b8a6"), ("Other", "🏷️", "#64748b"),
]


class Category(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="categories")
    name = models.CharField(max_length=40)
    color = models.CharField(max_length=7, default="#6366f1")
    icon = models.CharField(max_length=4, default="🏷️")

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "categories"
        constraints = [models.UniqueConstraint(fields=["user", "name"], name="uniq_category_per_user")]

    def __str__(self):
        return self.name


class Transaction(models.Model):
    INCOME, EXPENSE = "income", "expense"
    KINDS = [(INCOME, "Income"), (EXPENSE, "Expense")]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="transactions")
    kind = models.CharField(max_length=7, choices=KINDS)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.ForeignKey(Currency, on_delete=models.PROTECT, related_name="+")
    category = models.ForeignKey(Category, null=True, blank=True, on_delete=models.SET_NULL, related_name="transactions")
    description = models.CharField(max_length=120)
    date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "-id"]
        indexes = [models.Index(fields=["user", "date"])]

    def __str__(self):
        return f"{self.kind} {self.amount} {self.currency_id}"

    def in_currency(self, target):
        return convert(self.amount, self.currency, target)
