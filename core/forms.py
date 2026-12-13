from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.utils.translation import gettext_lazy as _


class LoginForm(AuthenticationForm):
    """فرم ورود با برچسب/راهنمای بومی‌سازی‌شده و پیام خطای ساده.

    پیام‌های پیش‌فرض جنگو برای کاربر مبهم‌اند؛ این‌جا کوتاه و روشن‌اند و
    با زبان فعال (فارسی/انگلیسی) نمایش داده می‌شوند.
    """

    error_messages = {
        "invalid_login": _("Username or password is incorrect."),
        "inactive": _("This account is disabled. Contact the administrator."),
    }

    username = forms.CharField(
        label=_("Username"),
        max_length=254,
        widget=forms.TextInput(
            attrs={
                "autofocus": True,
                "autocomplete": "username",
                "autocapitalize": "none",
                "spellcheck": "false",
                "dir": "ltr",
                "class": "auth-input",
                "placeholder": _("Enter your username"),
            }
        ),
    )
    password = forms.CharField(
        label=_("Password"),
        strip=False,
        widget=forms.PasswordInput(
            attrs={
                "autocomplete": "current-password",
                "dir": "ltr",
                "class": "auth-input auth-input-password",
                "placeholder": _("Enter your password"),
            }
        ),
    )
