
from django.conf import settings
from .models import Notification


def site_context(request):
    unread_count = 0
    if request.user.is_authenticated:
        unread_count = Notification.objects.filter(user=request.user, is_read=False).count()
    return {
        "google_login_enabled": bool(
            settings.SOCIALACCOUNT_PROVIDERS.get("google", {}).get("APP", {}).get("client_id")
        ),
        "unread_count": unread_count,
    }
