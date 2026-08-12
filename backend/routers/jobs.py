"""
Jobs router.
Poll endpoint for async job status (try-on, multiview, avatar creation).
"""
import logging

from fastapi import APIRouter, HTTPException

from services.job_queue import get_job, job_to_response

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/{job_id}", summary="Poll job status")
async def poll_job(job_id: str):
    """
    Poll the status of an async job.

    Status values:
      - queued     → job created, not yet started
      - processing → currently running (check `progress` 0-100)
      - done       → complete, `result` contains output
      - failed     → `error` contains failure reason

    Frontend should poll every 2s while status is queued/processing.
    """
    job = get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job_to_response(job)


@router.delete("/{job_id}", summary="Cancel/dismiss a job")
async def dismiss_job(job_id: str):
    """
    Dismiss a job record (e.g. after frontend has consumed the result,
    or user navigated away). Does not stop in-flight processing —
    only hides it from future polls if you choose to filter dismissed jobs.
    """
    from utils.supabase_client import get_client
    client = get_client()
    try:
        client.table("job_status").update({"dismissed": True}).eq("id", job_id).execute()
        return {"success": True}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
