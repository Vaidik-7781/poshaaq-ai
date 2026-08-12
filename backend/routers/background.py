import time
import logging
from fastapi import APIRouter, HTTPException

from models.requests import BackgroundRemovalRequest
from models.responses import BackgroundRemovalResponse
from services.rembg_service import remove_background

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post(
    "/remove",
    response_model=BackgroundRemovalResponse,
    summary="Remove image background",
)
async def remove_bg(req: BackgroundRemovalRequest):
    """
    Remove background from any image using rembg (U2Net).
    Returns PNG with transparent background stored in Supabase.

    Used for:
    - Cleaning garment product images before try-on
    - Isolating person from background for avatar creation
    - Wardrobe item upload cleanup
    """
    start = time.time()

    try:
        result_url = await remove_background(
            image_url=req.image_url,
            output_format=req.output_format,
        )
    except Exception as exc:
        logger.error(f"BG removal failed: {exc}", exc_info=True)
        raise HTTPException(status_code=502, detail=f"Background removal failed: {exc}")

    return BackgroundRemovalResponse(
        success=True,
        result_image_url=result_url,
        processing_time_ms=int((time.time() - start) * 1000),
    )
