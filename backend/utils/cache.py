"""
Two-tier cache:
  L1 — in-memory LRU (fast, session-scoped)
  L2 — Supabase persistent (survives restarts)
"""
import logging
from collections import OrderedDict
from threading import Lock
from typing import Optional

from utils.supabase_client import get_cached_tryon, save_tryon_cache
from utils.image_utils import cache_key

logger = logging.getLogger(__name__)

_MAX_MEMORY_ENTRIES = 200


class LRUCache:
    def __init__(self, max_size: int = _MAX_MEMORY_ENTRIES):
        self._cache: OrderedDict[str, str] = OrderedDict()
        self._max = max_size
        self._lock = Lock()

    def get(self, key: str) -> Optional[str]:
        with self._lock:
            if key in self._cache:
                self._cache.move_to_end(key)
                return self._cache[key]
        return None

    def set(self, key: str, value: str) -> None:
        with self._lock:
            if key in self._cache:
                self._cache.move_to_end(key)
            self._cache[key] = value
            if len(self._cache) > self._max:
                self._cache.popitem(last=False)

    def __len__(self) -> int:
        return len(self._cache)


_memory_cache = LRUCache()


def get_tryon_result(
    person_url: str,
    garment_url: str,
    category: str,
    pose: str,
) -> Optional[str]:
    """
    Look up cached try-on result.
    L1 first (memory), then L2 (Supabase).
    Returns result image URL or None.
    """
    key = cache_key(person_url, garment_url, category, pose)

    # L1
    result = _memory_cache.get(key)
    if result:
        logger.debug(f"L1 cache hit [{key[:8]}]")
        return result

    # L2
    result = get_cached_tryon(key)
    if result:
        logger.debug(f"L2 cache hit [{key[:8]}]")
        _memory_cache.set(key, result)   # promote to L1
        return result

    return None


def set_tryon_result(
    person_url: str,
    garment_url: str,
    category: str,
    pose: str,
    result_url: str,
) -> None:
    """Store result in both cache tiers."""
    key = cache_key(person_url, garment_url, category, pose)
    _memory_cache.set(key, result_url)
    save_tryon_cache(key, result_url)
    logger.debug(f"Cached result [{key[:8]}] → {result_url[:40]}...")


def get_chain_result(person_url: str, garment_urls: list, pose: str) -> Optional[str]:
    """Cache key for full outfit chain."""
    key = cache_key(person_url, *sorted(garment_urls), pose)
    result = _memory_cache.get(key)
    if result:
        return result
    result = get_cached_tryon(key)
    if result:
        _memory_cache.set(key, result)
    return result


def set_chain_result(
    person_url: str, garment_urls: list, pose: str, result_url: str
) -> None:
    key = cache_key(person_url, *sorted(garment_urls), pose)
    _memory_cache.set(key, result_url)
    save_tryon_cache(key, result_url)


def memory_cache_stats() -> dict:
    return {"l1_size": len(_memory_cache), "l1_max": _MAX_MEMORY_ENTRIES}
