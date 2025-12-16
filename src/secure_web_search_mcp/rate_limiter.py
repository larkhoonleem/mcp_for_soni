"""Rate limiting functionality."""

import time
from collections import defaultdict, deque
from typing import Dict, Deque


class RateLimiter:
    """Token bucket rate limiter with per-client tracking."""

    def __init__(self):
        """Initialize rate limiter."""
        # client_id -> deque of timestamps
        self._requests: Dict[str, Deque[float]] = defaultdict(deque)

    def is_allowed(self, client_id: str, limit: int, window_seconds: int = 60) -> bool:
        """
        Check if request is allowed under rate limit.

        Args:
            client_id: Client identifier
            limit: Maximum requests allowed in window
            window_seconds: Time window in seconds (default: 60)

        Returns:
            True if request is allowed, False if rate limit exceeded
        """
        now = time.time()
        cutoff = now - window_seconds

        # Get request queue for this client
        requests = self._requests[client_id]

        # Remove old requests outside the window
        while requests and requests[0] < cutoff:
            requests.popleft()

        # Check if under limit
        if len(requests) >= limit:
            return False

        # Add current request
        requests.append(now)
        return True

    def get_remaining(self, client_id: str, limit: int, window_seconds: int = 60) -> int:
        """
        Get remaining requests in current window.

        Args:
            client_id: Client identifier
            limit: Maximum requests allowed in window
            window_seconds: Time window in seconds (default: 60)

        Returns:
            Number of remaining requests
        """
        now = time.time()
        cutoff = now - window_seconds

        requests = self._requests[client_id]

        # Remove old requests
        while requests and requests[0] < cutoff:
            requests.popleft()

        return max(0, limit - len(requests))

    def reset(self, client_id: str):
        """Reset rate limit for a client."""
        if client_id in self._requests:
            del self._requests[client_id]

    def reset_all(self):
        """Reset all rate limits."""
        self._requests.clear()
