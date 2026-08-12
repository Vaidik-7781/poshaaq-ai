"""
Token-bucket rate limiter for external API calls.
Prevents hitting HuggingFace (30 req/hr) and Replicate limits.
Thread-safe. In-memory per process.
"""
import asyncio
import logging
import time
from collections import deque
from threading import Lock
from typing import Dict

logger = logging.getLogger(__name__)


class TokenBucketLimiter:
    """
    Sliding-window rate limiter.
    Tracks timestamps of recent calls in a deque.
    Blocks (async sleep) if limit would be exceeded.
    """

    def __init__(self, max_calls: int, window_seconds: int, name: str = "api"):
        self.max_calls       = max_calls
        self.window_seconds  = window_seconds
        self.name            = name
        self._timestamps: deque = deque()
        self._lock           = Lock()

    def _prune(self) -> None:
        """Remove timestamps older than window."""
        cutoff = time.monotonic() - self.window_seconds
        while self._timestamps and self._timestamps[0] < cutoff:
            self._timestamps.popleft()

    def available_slots(self) -> int:
        with self._lock:
            self._prune()
            return self.max_calls - len(self._timestamps)

    async def acquire(self) -> None:
        """
        Wait until a request slot is available, then claim it.
        Call this before every external API request.
        """
        while True:
            with self._lock:
                self._prune()
                if len(self._timestamps) < self.max_calls:
                    self._timestamps.append(time.monotonic())
                    return
                # calculate wait time until oldest slot expires
                oldest   = self._timestamps[0]
                wait_for = (oldest + self.window_seconds) - time.monotonic() + 0.1

            logger.warning(
                f"[{self.name}] Rate limit reached ({self.max_calls}/{self.window_seconds}s). "
                f"Waiting {wait_for:.1f}s..."
            )
            await asyncio.sleep(wait_for)

    def status(self) -> dict:
        with self._lock:
            self._prune()
            used = len(self._timestamps)
        return {
            "name":      self.name,
            "used":      used,
            "limit":     self.max_calls,
            "available": self.max_calls - used,
            "window_s":  self.window_seconds,
        }


# ── Shared limiters ───────────────────────────────────────────────────────────

# HuggingFace: 30 calls/hour on free tier (we cap at 28 for safety)
hf_limiter = TokenBucketLimiter(
    max_calls=28,
    window_seconds=3600,
    name="huggingface",
)

# Replicate: trial gives ~$5 free; ~50 calls. Cap at 45/day.
replicate_limiter = TokenBucketLimiter(
    max_calls=45,
    window_seconds=86400,
    name="replicate",
)

# Groq: 14,400 req/day free tier — very generous, light cap
groq_limiter = TokenBucketLimiter(
    max_calls=200,
    window_seconds=3600,
    name="groq",
)


def all_limiter_status() -> Dict[str, dict]:
    return {
        "huggingface": hf_limiter.status(),
        "replicate":   replicate_limiter.status(),
        "groq":        groq_limiter.status(),
    }
