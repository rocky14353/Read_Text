"""
app/core/rate_limiter.py — slowapi rate limiting configuration.
"""
from slowapi import Limiter
from slowapi.util import get_remote_address

# Use client IP as the rate-limit key
limiter = Limiter(key_func=get_remote_address)
