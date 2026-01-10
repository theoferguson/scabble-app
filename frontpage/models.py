from django.db import models
from django.utils import timezone


class LLMUsage(models.Model):
    """Track every LLM API call for cost monitoring and abuse prevention."""

    ip_address = models.CharField(max_length=64, db_index=True)
    feature = models.CharField(max_length=50, db_index=True)
    word = models.CharField(max_length=100)
    input_tokens = models.IntegerField()
    output_tokens = models.IntegerField()
    cached = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['ip_address', 'created_at']),
        ]

    @property
    def total_tokens(self):
        return self.input_tokens + self.output_tokens

    def __str__(self):
        return f"{self.feature} - {self.word[:20]} ({self.total_tokens} tokens)"


class RateLimit(models.Model):
    """Track rate limit attempts per IP."""

    ip_address = models.CharField(max_length=64, unique=True, db_index=True)
    request_count = models.IntegerField(default=0)
    window_start = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.ip_address}: {self.request_count} requests"
