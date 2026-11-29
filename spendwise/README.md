# SpendWise: Personal Expense Tracker (Django)

## Run
```bash
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo          # optional: demo users aditya / meera / rohan, password demo12345!
python manage.py createsuperuser    # optional: edit exchange rates in /admin/
python manage.py runserver
python manage.py test               # 11 tests: conversion, ownership, privacy, auth
```

## Feature map
| # | Feature | Where |
|---|---|---|
| 1 | Register / login / logout | `/register/`, `/accounts/login/`, logout button (POST) |
| 2 | Dashboard (income, expenses, balance, savings rate, charts) | `/` |
| 3 | Add / edit / delete expenses | `/expenses/add/`, `/transactions/` |
| 4 | Income management | `/income/add/`, `/transactions/` |
| 5 | Expense categories (custom icon + colour) | `/categories/` |
| 6 | Multi-currency + conversion | per-transaction currency; `/currencies/` |
| 7 | Preferred dashboard currency | `/settings/` |
| 8 | Public / private profiles | `/settings/` |
| 9 | Explore public users | `/explore/` |
| 10 | Shared summaries + transaction details | `/u/<username>/` (read-only) |
| 11 | Ownership restrictions | 404 on foreign records; see docs/DATABASE.md |
| 12 | Monthly reports and charts | `/reports/?month=YYYY-MM` |
| 13 | Responsive UI (sidebar → bottom tab bar, dark mode) | `static/tracker/app.css` |
| 14 | Database + docs | `docs/DATABASE.md`, this file |

## UX upgrades
Gradient balance card, savings rate, empty-state onboarding, search + filters + pagination, category icons and colours, auto-dismissing toasts, delete confirmation, mobile bottom navigation, dark mode, skip link and ARIA labels on charts, Chart.js bundled locally (works offline).

## Notes
- Exchange rates are seeded and indicative; update in `/admin/`. A live-rate API could replace the seed later.
- Set `SECRET_KEY`, `DEBUG=0`, `ALLOWED_HOSTS` env vars for deployment.
