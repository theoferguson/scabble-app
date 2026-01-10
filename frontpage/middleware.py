"""
Rate limiting middleware for cost control.
"""
import hashlib
from datetime import timedelta
from django.http import HttpResponse
from django.utils import timezone
from .models import RateLimit


class RateLimitMiddleware:
    """
    Simple rate limiting based on IP address.
    Limits requests per day to prevent abuse.
    """

    def __init__(self, get_response):
        self.get_response = get_response
        self.daily_limit = 50  # requests per day per IP
        self.window_hours = 24

    def __call__(self, request):
        # Only rate limit POST requests to dictionary lookup
        if request.method == 'POST' and request.path.startswith('/define'):
            ip_address = self._get_client_ip(request)
            hashed_ip = self._hash_ip(ip_address)

            if not self._check_rate_limit(hashed_ip):
                return HttpResponse(
                    "Rate limit exceeded. Please try again tomorrow.",
                    status=429
                )

        response = self.get_response(request)
        return response

    def _get_client_ip(self, request):
        """Extract client IP from request."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip

    def _hash_ip(self, ip_address: str) -> str:
        """Hash IP address for privacy."""
        return hashlib.sha256(ip_address.encode()).hexdigest()[:16]

    def _check_rate_limit(self, hashed_ip: str) -> bool:
        """
        Check if IP is within rate limits.
        Returns True if allowed, False if exceeded.
        """
        rate_limit, created = RateLimit.objects.get_or_create(
            ip_address=hashed_ip,
            defaults={'request_count': 0, 'window_start': timezone.now()}
        )

        # Reset if window has passed
        window_end = rate_limit.window_start + timedelta(hours=self.window_hours)
        if timezone.now() > window_end:
            rate_limit.request_count = 0
            rate_limit.window_start = timezone.now()
            rate_limit.save()

        # Check limit
        if rate_limit.request_count >= self.daily_limit:
            return False

        # Increment counter
        rate_limit.request_count += 1
        rate_limit.save()

        return True
