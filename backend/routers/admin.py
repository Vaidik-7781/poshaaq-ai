"""
Admin router.
Internal usage dashboard — try-on counts, error rates, cache performance.
Protect this in production with an admin-only auth check (not included
here — wire to your own admin user_id allowlist or a separate admin key).
"""
import logging
import os
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Header, HTTPException

from utils.cache import memory_cache_stats
from utils.rate_limiter import all_limiter_status
from utils.supabase_client import get_client

logger = logging.getLogger(__name__)
router = APIRouter()

ADMIN_KEY = os.getenv("ADMIN_API_KEY", "")


def _require_admin(x_admin_key: str = Header(default="")) -> None:
    if not ADMIN_KEY:
        logger.warning("ADMIN_API_KEY not set — admin routes are UNPROTECTED")
        return
    if x_admin_key != ADMIN_KEY:
        raise HTTPException(status_code=403, detail="Invalid admin key")


@router.get("/stats", summary="Overall usage statistics")
async def usage_stats(x_admin_key: str = Header(default="")):
    """
    Returns:
      - total try-on jobs (by status)
      - total users
      - total products
      - cache hit rate
      - rate limiter status (HF/Replicate/Groq usage)
    """
    _require_admin(x_admin_key)
    client = get_client()

    stats: dict = {}

    # job counts by status
    try:
        jobs = client.table("job_status").select("status").execute().data or []
        status_counts: dict = {}
        for j in jobs:
            status_counts[j["status"]] = status_counts.get(j["status"], 0) + 1
        stats["jobs"] = {"total": len(jobs), "by_status": status_counts}
    except Exception as exc:
        stats["jobs"] = {"error": str(exc)}

    # user count
    try:
        users = client.table("user_profiles").select("user_id", count="exact").execute()
        stats["total_users"] = users.count or 0
    except Exception:
        stats["total_users"] = None

    # product count
    try:
        products = client.table("products").select("id", count="exact").execute()
        stats["total_products"] = products.count or 0
    except Exception:
        stats["total_products"] = None

    # outfit count
    try:
        outfits = client.table("outfits").select("id", count="exact").execute()
        stats["total_outfits"] = outfits.count or 0
    except Exception:
        stats["total_outfits"] = None

    # cache + rate limits
    stats["cache"] = memory_cache_stats()
    stats["rate_limits"] = all_limiter_status()

    return stats


@router.get("/errors", summary="Recent failed jobs")
async def recent_errors(x_admin_key: str = Header(default=""), limit: int = 50):
    """List recent failed jobs with their error messages — debugging aid."""
    _require_admin(x_admin_key)
    client = get_client()

    try:
        result = (
            client.table("job_status")
            .select("id,user_id,job_type,error,created_at")
            .eq("status", "failed")
            .order("created_at", desc=True)
            .limit(limit)
            .execute()
        )
        return {"errors": result.data or []}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/usage-today", summary="Today's activity summary")
async def usage_today(x_admin_key: str = Header(default="")):
    """Try-on jobs created in the last 24 hours — useful for free-tier budget tracking."""
    _require_admin(x_admin_key)
    client = get_client()

    cutoff = (datetime.now(timezone.utc) - timedelta(hours=24)).isoformat()

    try:
        jobs = (
            client.table("job_status")
            .select("job_type,status")
            .gte("created_at", cutoff)
            .execute()
            .data or []
        )
        by_type: dict = {}
        for j in jobs:
            by_type.setdefault(j["job_type"], {"total": 0, "done": 0, "failed": 0})
            by_type[j["job_type"]]["total"] += 1
            if j["status"] == "done":
                by_type[j["job_type"]]["done"] += 1
            elif j["status"] == "failed":
                by_type[j["job_type"]]["failed"] += 1

        return {"last_24h": by_type, "total_jobs": len(jobs)}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.post("/cleanup-stale-jobs", summary="Force cleanup of stuck jobs")
async def cleanup_jobs(x_admin_key: str = Header(default="")):
    """Manually trigger stale job cleanup (normally runs on a schedule)."""
    _require_admin(x_admin_key)
    from services.job_queue import cleanup_stale_jobs
    count = cleanup_stale_jobs()
    return {"cleaned_up": count}
