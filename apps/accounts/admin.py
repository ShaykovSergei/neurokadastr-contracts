"""Технический Django Admin. Это не интерфейс управления организациями."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from apps.accounts.forms import AccountUserChangeForm, AccountUserCreationForm
from apps.accounts.models import User


@admin.register(User)
class AccountUserAdmin(DjangoUserAdmin):
    form = AccountUserChangeForm
    add_form = AccountUserCreationForm
    list_display = ("username", "email", "last_name", "first_name", "is_active", "is_staff", "id")
    list_filter = ("is_active", "is_staff", "is_superuser")
    search_fields = ("username", "email", "last_name", "first_name")
    ordering = ("username",)
    readonly_fields = ("id", "last_login", "date_joined", "updated_at")
    filter_horizontal = ("groups", "user_permissions")
    fieldsets = (
        (None, {"fields": ("id", "username", "password")}),
        (
            "Личные данные",
            {"fields": ("last_name", "first_name", "middle_name", "email", "phone")},
        ),
        (
            "Права",
            {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")},
        ),
        ("Даты", {"fields": ("last_login", "date_joined", "updated_at")}),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "username",
                    "email",
                    "usable_password",
                    "password1",
                    "password2",
                    "last_name",
                    "first_name",
                    "middle_name",
                    "phone",
                ),
            },
        ),
    )
