"""Small cache-backed limits for public authentication endpoints."""

from hashlib import sha256
from math import ceil

from django.core.cache import cache
from django.shortcuts import render


def _cache_key(request, scope):
    address = request.META.get("REMOTE_ADDR", "unknown")
    digest = sha256(address.encode("utf-8", errors="replace")).hexdigest()
    return f"smartaccess:rate-limit:v1:{scope}:{digest}"


def check_and_increment(request, scope, window_seconds):
    """Increment a client bucket and return its current count."""
    key = _cache_key(request, scope)
    if cache.add(key, 1, timeout=window_seconds):
        return 1
    try:
        return cache.incr(key)
    except ValueError:
        # The bucket can expire between the add and increment operations.
        cache.add(key, 1, timeout=window_seconds)
        return cache.get(key, 1)


def is_rate_limited(request, scope, limit):
    """Check whether a client has reached its request limit."""
    return cache.get(_cache_key(request, scope), 0) >= limit


def reset_rate_limit(request, scope):
    """Clear a client's bucket after successful authentication."""
    cache.delete(_cache_key(request, scope))


def throttled_response(request, retry_after_seconds):
    """Return a branded HTTP 429 response with a retry hint."""
    response = render(
        request,
        "429.html",
        {"retry_after_minutes": ceil(retry_after_seconds / 60)},
        status=429,
    )
    response["Retry-After"] = str(retry_after_seconds)
    return response
