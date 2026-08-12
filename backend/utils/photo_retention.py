"""
Photo Retention.
Scheduled cleanup job — auto-deletes consented photos past the retention
window unless they're actively used as a saved avatar source.

Run this via:
  - A cron job hitting POST /admin/cleanup-stale-jobs + this script, OR
  - APScheduler inside the FastAPI app (see main.py lifespan for wiring), OR
  - An external scheduler (GitHub Actions cron, Render cron job, etc.)
    calling: python -m utils.photo_retention
"""
import asyncio
import logging

from services.consent_service import cleanup_expired_photos
from services.job_queue import cleanup_stale_jobs

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


def run_retention_cleanup(retention_days: int = 90) -> dict:
    """
    Run both cleanup tasks:
      1. Delete photos past retention window (unless saved as avatar)
      2. Mark stale stuck jobs as failed
    Returns summary dict.
    """
    logger.info("Starting scheduled retention cleanup...")

    photos_deleted = cleanup_expired_photos(retention_days=retention_days)
    jobs_cleaned   = cleanup_stale_jobs(max_age_hours=24)

    summary = {
        "photos_deleted": photos_deleted,
        "stale_jobs_cleaned": jobs_cleaned,
    }
    logger.info(f"Retention cleanup complete: {summary}")
    return summary


# ── APScheduler wiring (optional, for in-process scheduling) ────────────────
#
# Add to main.py lifespan if you want this to run automatically every 24h
# without an external cron:
#
#   from apscheduler.schedulers.asyncio import AsyncIOScheduler
#   from utils.photo_retention import run_retention_cleanup
#
#   scheduler = AsyncIOScheduler()
#   scheduler.add_job(run_retention_cleanup, "interval", hours=24)
#   scheduler.start()
#
# Requires: pip install apscheduler


if __name__ == "__main__":
    # allows: python -m utils.photo_retention  (for external cron)
    run_retention_cleanup()
