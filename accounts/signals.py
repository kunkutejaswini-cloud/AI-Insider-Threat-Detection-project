from django.contrib.auth.signals import user_logged_in, user_login_failed
from django.dispatch import receiver
from .models import SystemAuditLog

def get_client_ip(request):
    """Extracts the IP address from the HTTP request headers."""
    if not request:
        return None
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0]
    return request.META.get('REMOTE_ADDR')

@receiver(user_logged_in)
def log_successful_login(sender, request, user, **kwargs):
    """Fires automatically when a user logs in successfully."""
    SystemAuditLog.objects.create(
        user=user,
        username_attempted=user.username,
        ip_address=get_client_ip(request),
        status='Success'
    )

@receiver(user_login_failed)
def log_failed_login(sender, credentials, request, **kwargs):
    """Fires automatically when a login attempt fails."""
    SystemAuditLog.objects.create(
        username_attempted=credentials.get('username', 'Unknown'),
        ip_address=get_client_ip(request),
        status='Failed'
    )