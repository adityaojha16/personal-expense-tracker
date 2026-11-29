from django.urls import path
from . import views as v

urlpatterns = [
    path("", v.dashboard, name="dashboard"),
    path("register/", v.register, name="register"),
    path("transactions/", v.transaction_list, name="transactions"),
    path("expenses/add/", v.transaction_create, {"kind": "expense"}, name="expense_add"),
    path("income/add/", v.transaction_create, {"kind": "income"}, name="income_add"),
    path("transactions/<int:pk>/edit/", v.transaction_edit, name="transaction_edit"),
    path("transactions/<int:pk>/delete/", v.transaction_delete, name="transaction_delete"),
    path("categories/", v.categories, name="categories"),
    path("categories/<int:pk>/edit/", v.category_edit, name="category_edit"),
    path("categories/<int:pk>/delete/", v.category_delete, name="category_delete"),
    path("reports/", v.reports, name="reports"),
    path("currencies/", v.currencies, name="currencies"),
    path("settings/", v.profile_settings, name="settings"),
    path("explore/", v.explore, name="explore"),
    path("u/<str:username>/", v.public_profile, name="public_profile"),
]
