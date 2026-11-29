import calendar
from datetime import date
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import CategoryForm, ProfileForm, RegisterForm, TransactionForm
from .models import Category, Currency, Transaction
from .services import summarize


def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome to SpendWise, {user.username}! Start by adding your first income.")
        return redirect("dashboard")
    return render(request, "registration/register.html", {"form": form})


@login_required
def dashboard(request):
    cur = request.user.profile.preferred_currency
    mine = Transaction.objects.filter(user=request.user)
    today = date.today()
    month = mine.filter(date__year=today.year, date__month=today.month)
    return render(request, "tracker/dashboard.html", {
        "cur": cur, "all": summarize(mine, cur), "month": summarize(month, cur),
        "recent": mine.select_related("currency", "category")[:6], "today": today,
        "empty": not mine.exists(),
    })


@login_required
def transaction_list(request):
    qs = Transaction.objects.filter(user=request.user).select_related("currency", "category")
    kind, cat, text = request.GET.get("kind", ""), request.GET.get("category", ""), request.GET.get("q", "").strip()
    if kind in ("income", "expense"):
        qs = qs.filter(kind=kind)
    if cat.isdigit():
        qs = qs.filter(category_id=cat)
    if text:
        qs = qs.filter(description__icontains=text)
    page = Paginator(qs, 15).get_page(request.GET.get("page"))
    params = request.GET.copy(); params.pop("page", None)
    return render(request, "tracker/transactions.html", {
        "page": page, "categories": Category.objects.filter(user=request.user),
        "kind": kind, "cat": cat, "q": text, "qs_extra": params.urlencode(),
        "cur": request.user.profile.preferred_currency,
    })


@login_required
def transaction_create(request, kind):
    form = TransactionForm(request.POST or None, user=request.user, kind=kind,
                           initial={"date": date.today()})
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"{kind.capitalize()} added.")
        return redirect("transactions")
    return render(request, "tracker/transaction_form.html", {"form": form, "kind": kind, "editing": False})


def _own_transaction(request, pk):
    # Ownership restriction: another user's record is indistinguishable from a missing one (404).
    return get_object_or_404(Transaction, pk=pk, user=request.user)


@login_required
def transaction_edit(request, pk):
    obj = _own_transaction(request, pk)
    form = TransactionForm(request.POST or None, instance=obj, user=request.user, kind=obj.kind)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Changes saved.")
        return redirect("transactions")
    return render(request, "tracker/transaction_form.html", {"form": form, "kind": obj.kind, "editing": True, "obj": obj})


@login_required
def transaction_delete(request, pk):
    obj = _own_transaction(request, pk)
    if request.method == "POST":
        obj.delete()
        messages.success(request, "Transaction deleted.")
        return redirect("transactions")
    return render(request, "tracker/confirm_delete.html", {"obj": obj, "what": "transaction", "back": "transactions"})


@login_required
def categories(request):
    form = CategoryForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Category created.")
        return redirect("categories")
    cats = Category.objects.filter(user=request.user)
    return render(request, "tracker/categories.html", {"form": form, "cats": cats})


@login_required
def category_edit(request, pk):
    obj = get_object_or_404(Category, pk=pk, user=request.user)
    form = CategoryForm(request.POST or None, instance=obj, user=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Category updated.")
        return redirect("categories")
    return render(request, "tracker/category_edit.html", {"form": form, "obj": obj})


@login_required
def category_delete(request, pk):
    obj = get_object_or_404(Category, pk=pk, user=request.user)
    if request.method == "POST":
        obj.delete()  # transactions keep existing, shown as "Uncategorised"
        messages.success(request, "Category deleted. Its transactions are now uncategorised.")
        return redirect("categories")
    return render(request, "tracker/confirm_delete.html", {"obj": obj, "what": "category", "back": "categories"})


@login_required
def reports(request):
    cur = request.user.profile.preferred_currency
    today = date.today()
    try:
        year, mon = (int(x) for x in request.GET.get("month", today.strftime("%Y-%m")).split("-"))
        date(year, mon, 1)
    except (ValueError, TypeError):
        year, mon = today.year, today.month
    mine = Transaction.objects.filter(user=request.user)
    month_qs = mine.filter(date__year=year, date__month=mon)
    # daily spending for the chosen month
    days = calendar.monthrange(year, mon)[1]
    daily = [0.0] * days
    for t in month_qs.filter(kind="expense").select_related("currency"):
        daily[t.date.day - 1] += float(t.in_currency(cur))
    last12 = summarize(mine.filter(date__gte=date(year - 1, mon, 1)), cur)["months"][-12:]
    prev_y, prev_m = (year, mon - 1) if mon > 1 else (year - 1, 12)
    next_y, next_m = (year, mon + 1) if mon < 12 else (year + 1, 1)
    return render(request, "tracker/reports.html", {
        "cur": cur, "s": summarize(month_qs, cur), "label": date(year, mon, 1),
        "daily": [round(x, 2) for x in daily], "days": list(range(1, days + 1)),
        "trend": last12, "prev": f"{prev_y}-{prev_m:02d}", "next": f"{next_y}-{next_m:02d}",
        "top": month_qs.filter(kind="expense").select_related("currency", "category").order_by("-amount")[:5],
    })


@login_required
def currencies(request):
    cur = request.user.profile.preferred_currency
    rows = [{"c": c, "per_pref": c.rate_per_usd / cur.rate_per_usd if cur.rate_per_usd else 0} for c in Currency.objects.all()]
    return render(request, "tracker/currencies.html", {"rows": rows, "cur": cur})


@login_required
def profile_settings(request):
    form = ProfileForm(request.POST or None, instance=request.user.profile)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Settings saved.")
        return redirect("settings")
    return render(request, "tracker/settings.html", {"form": form})


@login_required
def explore(request):
    q = request.GET.get("q", "").strip()
    users = User.objects.filter(profile__is_public=True).exclude(pk=request.user.pk).select_related("profile")
    if q:
        users = users.filter(Q(username__icontains=q) | Q(profile__bio__icontains=q))
    return render(request, "tracker/explore.html", {"users": users.order_by("username")[:60], "q": q})


@login_required
def public_profile(request, username):
    owner = get_object_or_404(User, username=username)
    is_me = owner == request.user
    if not owner.profile.is_public and not is_me:
        raise Http404  # private profiles are invisible to others
    # Viewer sees figures in THEIR preferred currency; read-only, no edit controls.
    cur = request.user.profile.preferred_currency
    qs = Transaction.objects.filter(user=owner)
    page = Paginator(qs.select_related("currency", "category"), 15).get_page(request.GET.get("page"))
    return render(request, "tracker/public_profile.html", {
        "owner": owner, "is_me": is_me, "cur": cur, "s": summarize(qs, cur), "page": page,
    })
