import time
import logging
from fastapi import APIRouter, HTTPException, BackgroundTasks

from models.requests import TryOnRequest, ChainTryOnRequest
from models.responses import TryOnResponse, ChainTryOnResponse, ErrorResponse
from services.idm_vton import run_tryon
from services.chain_tryon import chain_tryon
from utils.cache import get_tryon_result, set_tryon_result

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/single", response_model=TryOnResponse, summary="Single garment try-on")
async def single_tryon(req: TryOnRequest, background_tasks: BackgroundTasks):
    """
    Try a single garment on a person image.
    Uses L1/L2 cache — repeated requests return instantly.
    """
    start = time.time()

    # cache check
    cached_url = get_tryon_result(
        req.person_image_url,
        req.garment_image_url,
        req.category,
        req.pose,
    )
    if cached_url:
        return TryOnResponse(
            success=True,
            result_image_url=cached_url,
            cached=True,
            processing_time_ms=int((time.time() - start) * 1000),
            pose=req.pose,
        )

    try:
        result_url = await run_tryon(
            person_image_url=req.person_image_url,
            garment_image_url=req.garment_image_url,
            denoise_steps=req.denoise_steps,
        )
    except Exception as exc:
        logger.error(f"Try-on failed: {exc}", exc_info=True)
        raise HTTPException(status_code=502, detail=f"Try-on inference failed: {exc}")

    # cache result in background (don't block response)
    background_tasks.add_task(
        set_tryon_result,
        req.person_image_url,
        req.garment_image_url,
        req.category,
        req.pose,
        result_url,
    )

    return TryOnResponse(
        success=True,
        result_image_url=result_url,
        cached=False,
        processing_time_ms=int((time.time() - start) * 1000),
        pose=req.pose,
    )


@router.post("/chain", response_model=ChainTryOnResponse, summary="Multi-garment outfit try-on")
async def outfit_tryon(req: ChainTryOnRequest):
    """
    Chain multiple garments (shirt + jeans + shoes) on a person image.
    Garments are layered in correct order automatically.
    Max 5 garments per request.
    """
    start = time.time()

    if len(req.garments) > 5:
        raise HTTPException(status_code=400, detail="Max 5 garments per chain request")

    try:
        final_url, intermediate_urls = await chain_tryon(
            person_image_url=req.person_image_url,
            garments=req.garments,
            pose=req.pose,
            user_id=req.user_id,
        )
    except Exception as exc:
        logger.error(f"Chain try-on failed: {exc}", exc_info=True)
        raise HTTPException(status_code=502, detail=f"Chain try-on failed: {exc}")

    return ChainTryOnResponse(
        success=True,
        final_image_url=final_url,
        intermediate_urls=intermediate_urls,
        total_garments=len(req.garments),
        cached=len(intermediate_urls) == 0,
        processing_time_ms=int((time.time() - start) * 1000),
    )


# ── Async job endpoints (recommended for production) ──────────────────────────
# These wrap the same logic above but return immediately with a job_id.
# Frontend polls GET /jobs/{job_id} instead of waiting on this request.
# Use these instead of /single and /chain for any request that might take >5s.

@router.post("/single/async", summary="Submit single try-on as async job")
async def single_tryon_async(req: TryOnRequest, background_tasks: BackgroundTasks):
    """
    Non-blocking version of /tryon/single.
    Returns job_id immediately. Poll GET /jobs/{job_id} for the result.
    """
    from services.job_queue import create_job, run_job
    from utils.url_validator import validate_image_url

    validate_image_url(req.person_image_url)
    validate_image_url(req.garment_image_url)

    # cache check up front — if cached, skip the job entirely
    cached_url = get_tryon_result(req.person_image_url, req.garment_image_url, req.category, req.pose)
    if cached_url:
        return {"job_id": None, "status": "done", "cached": True, "result": {"result_image_url": cached_url}}

    job_id = create_job(
        user_id=None,
        job_type="tryon_single",
        input_payload={
            "person_image_url": req.person_image_url,
            "garment_image_url": req.garment_image_url,
            "category": req.category,
            "pose": req.pose,
        },
    )

    async def _work():
        url = await run_tryon(
            person_image_url=req.person_image_url,
            garment_image_url=req.garment_image_url,
            denoise_steps=req.denoise_steps,
        )
        set_tryon_result(req.person_image_url, req.garment_image_url, req.category, req.pose, url)
        return {"result_image_url": url, "pose": req.pose}

    background_tasks.add_task(run_job, job_id, _work)
    return {"job_id": job_id, "status": "queued"}


@router.post("/chain/async", summary="Submit chained outfit try-on as async job")
async def chain_tryon_async(req: ChainTryOnRequest, background_tasks: BackgroundTasks):
    """
    Non-blocking version of /tryon/chain.
    Returns job_id immediately. Poll GET /jobs/{job_id} for the result.
    Recommended for any multi-garment request (these reliably take 30-100s).
    """
    from services.job_queue import create_job, run_job
    from utils.url_validator import validate_image_url

    if len(req.garments) > 5:
        raise HTTPException(status_code=400, detail="Max 5 garments per chain request")

    validate_image_url(req.person_image_url)
    for g in req.garments:
        validate_image_url(g.garment_image_url)

    job_id = create_job(
        user_id=req.user_id,
        job_type="tryon_chain",
        input_payload={
            "person_image_url": req.person_image_url,
            "garments": [g.model_dump() for g in req.garments],
            "pose": req.pose,
        },
    )

    async def _work():
        final_url, intermediate_urls = await chain_tryon(
            person_image_url=req.person_image_url,
            garments=req.garments,
            pose=req.pose,
            user_id=req.user_id,
        )
        return {
            "final_image_url": final_url,
            "intermediate_urls": intermediate_urls,
            "total_garments": len(req.garments),
        }

    background_tasks.add_task(run_job, job_id, _work)
    return {"job_id": job_id, "status": "queued"}


# ── Quality-gated single try-on (recommended default) ──────────────────────────

@router.post("/single/quality-gated", summary="Single try-on with automatic quality retry")
async def single_tryon_quality_gated(req: TryOnRequest, background_tasks: BackgroundTasks):
    """
    Same as /single/async, but wraps generation in a vision-model quality
    gate: if the result scores below threshold (garment missing, body
    distorted, major artifacts), automatically retries once with adjusted
    denoise steps before returning. The response includes the quality
    critique so the frontend can show a confidence indicator, or warn the
    user honestly if even the retry came out flawed rather than silently
    serving a broken image.

    This is the RECOMMENDED endpoint for production use over the plain
    /single/async — costs one extra Groq vision call (~1-2s) but catches
    the silent-failure case that previously went completely undetected.
    """
    from services.job_queue import create_job, run_job
    from services.quality_scorer import generate_with_quality_gate
    from utils.url_validator import validate_image_url

    validate_image_url(req.person_image_url)
    validate_image_url(req.garment_image_url)

    job_id = create_job(
        user_id=None,
        job_type="tryon_quality_gated",
        input_payload={
            "person_image_url": req.person_image_url,
            "garment_image_url": req.garment_image_url,
            "category": req.category,
        },
    )

    async def _generate():
        return await run_tryon(
            person_image_url=req.person_image_url,
            garment_image_url=req.garment_image_url,
            denoise_steps=req.denoise_steps,
        )

    async def _work():
        result = await generate_with_quality_gate(_generate, max_retries=1)
        if result["result_image_url"]:
            set_tryon_result(
                req.person_image_url, req.garment_image_url,
                req.category, req.pose, result["result_image_url"],
            )
        return result

    background_tasks.add_task(run_job, job_id, _work)
    return {"job_id": job_id, "status": "queued"}
