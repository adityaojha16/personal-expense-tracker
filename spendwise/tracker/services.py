"""Aggregation helpers. All totals are converted to a single target currency."""
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from .models import Transaction, convert

TWO = Decimal("0.01")


def q(x):
    return Decimal(x).quantize(TWO, rounding=ROUND_HALF_UP)


def summarize(qs, target):
    """Return dict(income, expense, balance, by_category, by_month) in `target` currency."""
    income = expense = Decimal(0)
    by_cat = defaultdict(lambda: Decimal(0))
    cat_meta = {}
    by_month = defaultdict(lambda: {"income": Decimal(0), "expense": Decimal(0)})
    for t in qs.select_related("currency", "category"):
        v = convert(t.amount, t.currency, target)
        key = t.date.strftime("%Y-%m")
        if t.kind == Transaction.INCOME:
            income += v
            by_month[key]["income"] += v
        else:
            expense += v
            by_month[key]["expense"] += v
            name = t.category.name if t.category else "Uncategorised"
            by_cat[name] += v
            cat_meta[name] = (t.category.color if t.category else "#94a3b8", t.category.icon if t.category else "❔")
    cats = sorted(by_cat.items(), key=lambda kv: -kv[1])
    return {
        "income": q(income), "expense": q(expense), "balance": q(income - expense),
        "savings_rate": int((income - expense) / income * 100) if income else 0,
        "categories": [{"name": n, "total": q(v), "color": cat_meta[n][0], "icon": cat_meta[n][1],
                        "pct": int(v / expense * 100) if expense else 0} for n, v in cats],
        "months": [{"month": k, "income": q(v["income"]), "expense": q(v["expense"])} for k, v in sorted(by_month.items())],
    }
