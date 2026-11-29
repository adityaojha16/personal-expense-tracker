from datetime import date
from decimal import Decimal
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from .models import Category, Currency, Transaction, convert


class Base(TestCase):
    def setUp(self):
        self.a = User.objects.create_user("alice", password="pw-Strong-123")
        self.b = User.objects.create_user("bob", password="pw-Strong-123")
        self.inr, self.usd = Currency.objects.get(pk="INR"), Currency.objects.get(pk="USD")
        self.tx = Transaction.objects.create(user=self.a, kind="expense", amount=Decimal("100"),
                                             currency=self.usd, description="Lunch", date=date.today())


class ConversionTests(Base):
    def test_usd_to_inr(self):
        self.assertEqual(convert(Decimal("10"), self.usd, self.inr), Decimal("880"))

    def test_roundtrip(self):
        v = convert(convert(Decimal("55.5"), self.inr, self.usd), self.usd, self.inr)
        self.assertAlmostEqual(float(v), 55.5, places=4)

    def test_dashboard_uses_preferred_currency(self):
        self.client.login(username="alice", password="pw-Strong-123")
        r = self.client.get(reverse("dashboard"))
        self.assertContains(r, "₹8,800.00")


class OwnershipTests(Base):
    def setUp(self):
        super().setUp()
        self.client.login(username="bob", password="pw-Strong-123")

    def test_cannot_edit_others_transaction(self):
        self.assertEqual(self.client.get(reverse("transaction_edit", args=[self.tx.pk])).status_code, 404)
        r = self.client.post(reverse("transaction_edit", args=[self.tx.pk]),
                             {"amount": "1", "currency": "USD", "description": "hacked", "date": "2026-01-01"})
        self.assertEqual(r.status_code, 404)
        self.tx.refresh_from_db(); self.assertEqual(self.tx.description, "Lunch")

    def test_cannot_delete_others_transaction(self):
        self.assertEqual(self.client.post(reverse("transaction_delete", args=[self.tx.pk])).status_code, 404)
        self.assertTrue(Transaction.objects.filter(pk=self.tx.pk).exists())

    def test_cannot_use_others_category(self):
        cat = Category.objects.filter(user=self.a).first()
        r = self.client.post(reverse("expense_add"), {"amount": "5", "currency": "INR", "category": cat.pk,
                                                       "description": "x", "date": "2026-01-01"})
        self.assertEqual(r.status_code, 200)  # form re-rendered with error
        self.assertFalse(Transaction.objects.filter(user=self.b).exists())

    def test_cannot_touch_others_category(self):
        cat = Category.objects.filter(user=self.a).first()
        self.assertEqual(self.client.post(reverse("category_delete", args=[cat.pk])).status_code, 404)

    def test_anonymous_redirected(self):
        self.client.logout()
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 302)


class ProfileTests(Base):
    def test_private_profile_hidden_public_visible(self):
        self.client.login(username="bob", password="pw-Strong-123")
        self.assertEqual(self.client.get(reverse("public_profile", args=["alice"])).status_code, 404)
        self.a.profile.is_public = True; self.a.profile.save()
        r = self.client.get(reverse("public_profile", args=["alice"]))
        self.assertContains(r, "Lunch"); self.assertNotContains(r, "transaction_edit")
        self.assertContains(self.client.get(reverse("explore")), "alice")

    def test_private_not_listed(self):
        self.client.login(username="bob", password="pw-Strong-123")
        self.assertNotContains(self.client.get(reverse("explore")), "alice")


class AuthTests(TestCase):
    def test_register_login_logout(self):
        r = self.client.post(reverse("register"), {"username": "newbie", "password1": "Xk9#mQ2vLp", "password2": "Xk9#mQ2vLp"})
        self.assertRedirects(r, reverse("dashboard"))
        self.assertEqual(Category.objects.filter(user__username="newbie").count(), 9)
        self.client.post(reverse("logout"))
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 302)
