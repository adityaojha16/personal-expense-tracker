# Database design

SQLite via Django ORM. Currency is the exchange-rate pivot (rates are *units per 1 USD*).

```
auth_user 1──1 Profile (bio, is_public, preferred_currency → Currency)
auth_user 1──* Category (name, icon, color)        UNIQUE(user, name)
auth_user 1──* Transaction (kind, amount, currency → Currency, category → Category NULL, description, date)
Currency (code PK, name, symbol, rate_per_usd)
```

| Table | Key points |
|---|---|
| `Currency` | Seeded with 10 currencies by migration `0002`. Admin can edit rates. |
| `Profile` | Auto-created by a `post_save` signal on `User`. Default currency INR, private by default. |
| `Category` | Per-user; 9 defaults created at signup. Deleting sets `Transaction.category` to NULL ("Uncategorised"). |
| `Transaction` | `kind` = income/expense. Income and expenses share one table. Index on `(user, date)`. |

**Conversion:** `value_in_target = amount / rate(src) * rate(target)`. Totals are computed per transaction at read time, so changing a rate or your preferred currency updates every figure instantly.

## Access control
- Every private view is `@login_required`.
- Records are fetched with `get_object_or_404(Model, pk=pk, user=request.user)`: another user's record returns **404**, so existence is not leaked.
- Forms limit the category dropdown to the user's own categories and force `user`/`kind` server-side.
- Public profile: private profiles return 404 to everyone except the owner; public ones are read-only (no edit/delete controls, no edit routes).
- Delete actions require POST + CSRF.
