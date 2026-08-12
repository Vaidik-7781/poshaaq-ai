import time
import logging
from fastapi import APIRouter, HTTPException

from models.requests import MultiViewRequest
from models.responses import MultiViewResponse, ViewImage
from services.chain_tryon import generate_multiview

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post(
    "/generate",
    response_model=MultiViewResponse,
    summary="Generate try-on from multiple angles",
)
async def multiview(req: MultiViewRequest):
    """
    Generate outfit try-on from multiple viewing angles.
    Default: front / back / left / right / close-up.

    Strategy:
    - Generate full outfit chain for front view first
    - Run each additional angle concurrently
    - Falls back to front view if a specific angle fails

    Processing time: ~60–120s for 5 angles with full outfit.
    """
    start = time.time()

    if not req.garments:
        raise HTTPException(status_code=400, detail="At least one garment required")

    poses = [p if isinstance(p, str) else p.value for p in req.poses]

    try:
        views = await generate_multiview(
            person_image_url=req.person_image_url,
            garments=req.garments,
            poses=poses,
            user_id=req.user_id,
        )
    except Exception as exc:
        logger.error(f"Multi-view generation failed: {exc}", exc_info=True)
        raise HTTPException(status_code=502, detail=f"Multi-view failed: {exc}")

    view_images = [ViewImage(pose=v["pose"], image_url=v["image_url"]) for v in views]

    return MultiViewResponse(
        success=True,
        views=view_images,
        processing_time_ms=int((time.time() - start) * 1000),
    )
