from django.urls import reverse

CONST_WARN_REQUEST_METHODS = ["POST", "PUT", "PATCH"]
CONST_SAFE_REQUEST_METHODS = ["GET", "HEAD", "OPTIONS"]
CONST_SENSITIVE_PATHS = [
    reverse("register"),
    reverse("login"),
    reverse("forget-password"),
    reverse("change-password"),
    reverse("logout"),
]
