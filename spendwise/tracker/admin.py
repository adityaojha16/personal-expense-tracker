from django.contrib import admin
from .models import Category, Currency, Profile, Transaction

@admin.register(Currency)
class CurrencyAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "symbol", "rate_per_usd")
    list_editable = ("rate_per_usd",)

admin.site.register(Profile)
admin.site.register(Category)
admin.site.register(Transaction)
