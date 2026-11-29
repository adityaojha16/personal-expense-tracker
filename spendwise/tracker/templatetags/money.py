from decimal import Decimal
from django import template

register = template.Library()


@register.filter
def money(value, symbol=""):
    try:
        v = Decimal(value)
    except Exception:
        return value
    return f"{symbol}{v:,.2f}"


@register.simple_tag
def conv(txn, cur):
    """Amount of a transaction converted to `cur`, formatted with symbol."""
    return f"{cur.symbol}{txn.in_currency(cur):,.2f}"


@register.filter
def field_class(bound_field):
    return "has-error" if bound_field.errors else ""
