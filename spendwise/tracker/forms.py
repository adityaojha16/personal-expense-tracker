from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Category, Profile, Transaction


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=False)

    class Meta:
        model = User
        fields = ("username", "email")


class TransactionForm(forms.ModelForm):
    class Meta:
        model = Transaction
        fields = ("amount", "currency", "category", "description", "date")
        widgets = {"date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
                   "amount": forms.NumberInput(attrs={"step": "0.01", "min": "0.01", "inputmode": "decimal"})}

    def __init__(self, *args, user, kind, **kwargs):
        super().__init__(*args, **kwargs)
        self.user, self.kind = user, kind
        self.fields["category"].queryset = Category.objects.filter(user=user)  # ownership: only own categories
        self.fields["category"].required = False
        self.fields["category"].empty_label = "— none —"
        if kind == Transaction.INCOME:
            del self.fields["category"]
        if not self.instance.pk:
            self.fields["currency"].initial = user.profile.preferred_currency_id

    def clean_amount(self):
        a = self.cleaned_data["amount"]
        if a <= 0:
            raise forms.ValidationError("Amount must be greater than zero.")
        return a

    def save(self, commit=True):
        obj = super().save(commit=False)
        obj.user, obj.kind = self.user, self.kind
        if commit:
            obj.save()
        return obj


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ("name", "icon", "color")
        widgets = {"color": forms.TextInput(attrs={"type": "color"}),
                   "icon": forms.TextInput(attrs={"maxlength": 4})}

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean_name(self):
        n = self.cleaned_data["name"].strip()
        qs = Category.objects.filter(user=self.user, name__iexact=n).exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError("You already have a category with this name.")
        return n

    def save(self, commit=True):
        obj = super().save(commit=False)
        obj.user = self.user
        if commit:
            obj.save()
        return obj


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ("bio", "is_public", "preferred_currency")
