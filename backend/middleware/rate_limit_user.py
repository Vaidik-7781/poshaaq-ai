"""
Per-user rate limiting.
Distinct from utils/rate_limiter.py (which throttles OUR calls to HuggingFace/
Replicate/Groq globally). This module limits how many requests a SINGLE USER
can make, so one abusive user can't burn through the entire shared HF/Replicate
quota and lock out everyone else.

In-memory sliding window per user_id. For multi-instance deployments, swap
the backing store for Redis (same interface, just replace the dict).
"""
import logging
import time
from collections import defaultdict, deque
from threading import Lock
from typing import Optional

from fastapi import HTTPException, Request

logger = logging.getLogger(__name__)


class PerUserLimiter:
    def __init__(self, max_requests: int, window_seconds: int, name: str = "user"):
        self.max_requests   = max_requests
        self.window_seconds = window_seconds
        self.name           = name
        self._buckets: dict[str, deque] = defaultdict(deque)
        self._lock = Lock()

    def _prune(self, user_id: str) -> None:
        cutoff = time.monotonic() - self.window_seconds
        bucket = self._buckets[user_id]
        while bucket and bucket[0] < cutoff:
            bucket.popleft()

    def check_and_consume(self, user_id: str) -> tuple[bool, int]:
        """
        Returns (allowed, retry_after_seconds).
        If allowed=False, caller should reject with 429.
        """
        with self._lock:
            self._prune(user_id)
            bucket = self._buckets[user_id]

            if len(bucket) >= self.max_requests:
                oldest = bucket[0]
                retry_after = int((oldest + self.window_seconds) - time.monotonic()) + 1
                return False, max(retry_after, 1)

            bucket.append(time.monotonic())
            return True, 0

    def remaining(self, user_id: str) -> int:
        with self._lock:
            self._prune(user_id)
            return max(self.max_requests - len(self._buckets[user_id]), 0)


# ── Limiter instances per endpoint category ───────────────────────────────────
# Try-on is expensive (uses shared HF/Replicate quota) — strictest limit
tryon_user_limiter = PerUserLimiter(max_requests=10, window_seconds=3600, name="tryon")

# Stylist suggestions use Groq (generous free tier) — looser limit
stylist_user_limiter = PerUserLimiter(max_requests=30, window_seconds=3600, name="stylist")

# General API calls — generous catch-all
general_user_limiter = PerUserLimiter(max_requests=300, window_seconds=3600, name="general")


def enforce_user_limit(limiter: PerUserLimiter, user_id: Optional[str]) -> None:
    """
    Call this at the top of a route handler.
    Raises HTTPException(429) if the user has exceeded their limit.
    Anonymous (user_id=None) requests are bucketed under a shared 'anonymous' key —
    deliberately stricter exposure since we can't distinguish individual anon users
    by IP alone without more infra; tighten further by passing request.client.host
    as the bucket key if needed.
    """
    bucket_key = user_id or "anonymous"
    allowed, retry_after = limiter.check_and_consume(bucket_key)

    if not allowed:
        logger.warning(f"[{limiter.name}] rate limit hit for user={bucket_key}")
        raise HTTPException(
            status_code=429,
            detail=f"Rate limit exceeded. Try again in {retry_after} seconds.",
            headers={"Retry-After": str(retry_after)},
        )


def get_client_ip(request: Request) -> str:
    """Extract client IP, respecting common proxy headers (for anon rate limiting)."""
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"
