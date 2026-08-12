"""
Job Queue Service.
Converts long-running try-on calls (20-100s) into async jobs.

Flow:
  1. POST /tryon/single → creates job, returns job_id immediately, runs in background
  2. Frontend polls GET /jobs/{job_id} every 2s
  3. Job transitions: queued → processing → done | failed

Storage: Supabase `job_status` table (persistent, survives restarts)
Execution: FastAPI BackgroundTasks (in-process). For real scale, swap for
Celery/RQ + Redis — documented at bottom of this file.
"""
import asyncio
import logging
import time
import traceback
import uuid
from enum import Enum
from typing import Any, Callable, Optional

from utils.supabase_client import get_client

logger = logging.getLogger(__name__)


class JobStatus(str, Enum):
    QUEUED     = "queued"
    PROCESSING = "processing"
    DONE       = "done"
    FAILED     = "failed"


def create_job(user_id: Optional[str], job_type: str, input_payload: dict) -> str:
    """Create a new job row. Returns job_id."""
    job_id = uuid.uuid4().hex
    client = get_client()
    client.table("job_status").insert({
        "id":         job_id,
        "user_id":    user_id,
        "job_type":   job_type,
        "status":     JobStatus.QUEUED.value,
        "input":      input_payload,
        "result_url": None,
        "error":      None,
        "progress":   0,
    }).execute()
    logger.info(f"Job created [{job_id[:8]}] type={job_type}")
    return job_id


def update_job(
    job_id: str,
    status: Optional[JobStatus] = None,
    result: Optional[dict] = None,
    error: Optional[str] = None,
    progress: Optional[int] = None,
) -> None:
    """Update job row. Call from within the background task."""
    client = get_client()
    data: dict = {}
    if status is not None:
        data["status"] = status.value
    if result is not None:
        data["result"] = result
    if error is not None:
        data["error"] = error
    if progress is not None:
        data["progress"] = progress
    if not data:
        return
    try:
        client.table("job_status").update(data).eq("id", job_id).execute()
    except Exception as exc:
        logger.error(f"Failed to update job {job_id[:8]}: {exc}")


def get_job(job_id: str) -> Optional[dict]:
    """Fetch current job state."""
    client = get_client()
    try:
        resp = client.table("job_status").select("*").eq("id", job_id).single().execute()
        return resp.data
    except Exception:
        return None


async def run_job(job_id: str, coro_factory: Callable[[], Any]) -> None:
    """
    Execute the actual async work for a job, updating status as it goes.
    `coro_factory` is a zero-arg callable returning the awaitable to run
    (so we can call it lazily inside this wrapper, after marking 'processing').

    Usage:
        job_id = create_job(user_id, "tryon_single", {...})
        background_tasks.add_task(run_job, job_id, lambda: run_tryon(...))
        return {"job_id": job_id}
    """
    update_job(job_id, status=JobStatus.PROCESSING, progress=10)
    start = time.time()
    try:
        result = await coro_factory()
        elapsed_ms = int((time.time() - start) * 1000)

        # normalise result into a dict for storage
        if isinstance(result, str):
            payload = {"result_url": result}
        elif isinstance(result, tuple):
            payload = {"result_url": result[0], "extra": result[1] if len(result) > 1 else None}
        elif isinstance(result, dict):
            payload = result
        else:
            payload = {"result_url": str(result)}

        payload["processing_time_ms"] = elapsed_ms
        update_job(job_id, status=JobStatus.DONE, result=payload, progress=100)
        logger.info(f"Job complete [{job_id[:8]}] in {elapsed_ms}ms")

    except Exception as exc:
        logger.error(f"Job failed [{job_id[:8]}]: {exc}", exc_info=True)
        update_job(
            job_id,
            status=JobStatus.FAILED,
            error=f"{type(exc).__name__}: {str(exc)[:500]}",
            progress=0,
        )


def job_to_response(job: dict) -> dict:
    """Shape job row into the API response format."""
    return {
        "job_id":   job["id"],
        "status":   job["status"],
        "progress": job.get("progress", 0),
        "result":   job.get("result"),
        "error":    job.get("error"),
        "created_at": job.get("created_at"),
    }


# ── Cleanup ───────────────────────────────────────────────────────────────────

def cleanup_stale_jobs(max_age_hours: int = 24) -> int:
    """
    Mark jobs stuck in 'processing' for too long as failed.
    Run periodically (cron / scheduled task) to avoid zombie jobs.
    """
    client = get_client()
    cutoff_iso = time.strftime(
        "%Y-%m-%dT%H:%M:%S",
        time.gmtime(time.time() - max_age_hours * 3600),
    )
    try:
        result = (
            client.table("job_status")
            .update({"status": JobStatus.FAILED.value, "error": "Timed out (stale job cleanup)"})
            .eq("status", JobStatus.PROCESSING.value)
            .lt("created_at", cutoff_iso)
            .execute()
        )
        count = len(result.data or [])
        if count:
            logger.warning(f"Cleaned up {count} stale jobs")
        return count
    except Exception as exc:
        logger.error(f"Stale job cleanup failed: {exc}")
        return 0


# ── Scale-up note ─────────────────────────────────────────────────────────────
#
# This in-process BackgroundTasks approach works for low/medium traffic on a
# single backend instance. It does NOT survive a server restart mid-job, and
# does NOT scale across multiple backend instances/workers.
#
# To scale beyond ~50 concurrent users, swap this for:
#   - Celery + Redis (or RabbitMQ) as the broker
#   - A dedicated worker process pool for try-on jobs
#   - Same `job_status` table schema works unchanged as the result store
#
# The router-facing API (`create_job`, `get_job`, `job_to_response`) is
# designed to stay identical when you make that swap — only `run_job`'s
# execution mechanism changes (becomes `celery_task.delay(...)` instead of
# `background_tasks.add_task(...)`).
