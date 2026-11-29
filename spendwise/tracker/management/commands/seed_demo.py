import random
from datetime import date, timedelta
from decimal import Decimal
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from tracker.models import Category, Currency, Transaction


class Command(BaseCommand):
    help = "Create demo users (password: demo12345!) with sample data."

    def handle(self, *a, **k):
        random.seed(7)
        for name, bio, pub in [("aditya", "IT student tracking every rupee", True), ("meera", "Saving for a laptop", True), ("rohan", "Private budget", False)]:
            u, new = User.objects.get_or_create(username=name)
            if not new:
                continue
            u.set_password("demo12345!"); u.save()
            u.profile.bio, u.profile.is_public = bio, pub; u.profile.save()
            inr, usd, eur = (Currency.objects.get(pk=c) for c in ("INR", "USD", "EUR"))
            cats = list(Category.objects.filter(user=u).exclude(name="Salary"))
            today = date.today()
            for m in range(6):
                d0 = (today.replace(day=1) - timedelta(days=30 * m)).replace(day=1)
                Transaction.objects.create(user=u, kind="income", amount=Decimal(random.randint(18, 26) * 1000), currency=inr, description="Stipend / pocket money", date=d0)
                if m % 2 == 0:
                    Transaction.objects.create(user=u, kind="income", amount=Decimal(random.randint(40, 120)), currency=usd, description="Freelance gig", date=d0 + timedelta(days=9))
                for _ in range(random.randint(8, 12)):
                    c = random.choice(cats)
                    cur, amt = (inr, random.randint(60, 2500)) if random.random() > .12 else (eur, random.randint(5, 30))
                    Transaction.objects.create(user=u, kind="expense", amount=Decimal(amt), currency=cur, category=c,
                                               description=random.choice(["Canteen", "Metro card", "Groceries", "Netflix", "Books", "Pharmacy", "Cab", "Snacks"]),
                                               date=d0 + timedelta(days=random.randint(0, 27)))
        self.stdout.write("Demo users: aditya, meera, rohan / demo12345!")
