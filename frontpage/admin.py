from django.contrib import admin
from .models import LLMUsage, RateLimit


@admin.register(LLMUsage)
class LLMUsageAdmin(admin.ModelAdmin):
    list_display = ['word', 'feature', 'total_tokens', 'cached', 'created_at', 'ip_address']
    list_filter = ['feature', 'cached', 'created_at']
    search_fields = ['word', 'ip_address']
    readonly_fields = ['ip_address', 'feature', 'word', 'input_tokens', 'output_tokens', 'cached', 'created_at']
    date_hierarchy = 'created_at'

    def has_add_permission(self, request):
        return False


@admin.register(RateLimit)
class RateLimitAdmin(admin.ModelAdmin):
    list_display = ['ip_address', 'request_count', 'window_start']
    search_fields = ['ip_address']
    readonly_fields = ['ip_address', 'request_count', 'window_start']

    def has_add_permission(self, request):
        return False
