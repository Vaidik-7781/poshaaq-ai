import time
import logging
import uuid
from fastapi import APIRouter, HTTPException

from models.requests import AvatarRequest, AvatarCustomizeRequest, SizeRecommendationRequest
from models.responses import AvatarResponse, DetectedMeasurements, SizeRecommendation
from services.mediapipe_service import get_body_measurements
from services.smplx_service import generate_mesh_from_photo
from services.size_calculator import recommend_size
from utils.image_utils import get_dominant_skin_tone, download_image
from utils.supabase_client import save_avatar

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/create", response_model=AvatarResponse, summary="Create 3D avatar from photo")
async def create_avatar(req: AvatarRequest):
    """
    Full pipeline:
      1. MediaPipe → extract body landmarks from photo
      2. Calculate real-world measurements using height input
      3. SMPLify-X → generate 3D mesh (.obj)
      4. Extract skin tone from photo
      5. Store mesh + preview in Supabase
      6. Return avatar_id + URLs
    """
    start = time.time()

    # Step 1+2: landmarks → measurements
    try:
        measurements = await get_body_measurements(
            image_url=req.photo_url,
            height_cm=req.measurements.height_cm,
            weight_kg=req.measurements.weight_kg,
        )
    except Exception as exc:
        logger.error(f"MediaPipe failed: {exc}", exc_info=True)
        raise HTTPException(status_code=422, detail=f"Body detection failed: {exc}")

    # fallback: use manually provided measurements if MediaPipe fails
    if measurements is None:
        logger.warning("MediaPipe returned no landmarks, using manual measurements")
        measurements = {
            "height_cm":       req.measurements.height_cm,
            "shoulder_width_cm": req.measurements.shoulder_cm or (req.measurements.chest_cm or 90) / 2.6,
            "chest_cm":        req.measurements.chest_cm  or 90,
            "waist_cm":        req.measurements.waist_cm  or 76,
            "hip_cm":          req.measurements.hip_cm    or 96,
            "inseam_cm":       req.measurements.inseam_cm or 78,
            "arm_length_cm":   58,
            "torso_length_cm": 52,
            "confidence":      0.0,
        }

    # Step 3: generate 3D mesh
    try:
        mesh_url, preview_url = await generate_mesh_from_photo(
            photo_url=req.photo_url,
            measurements=measurements,
        )
    except Exception as exc:
        logger.error(f"Mesh generation failed: {exc}", exc_info=True)
        raise HTTPException(status_code=502, detail=f"3D mesh generation failed: {exc}")

    # Step 4: skin tone
    try:
        img_bytes  = await download_image(req.photo_url)
        skin_tone  = req.skin_tone_override or get_dominant_skin_tone(img_bytes)
    except Exception:
        skin_tone = "#C68642"   # default medium

    # Step 5: persist
    avatar_id = str(uuid.uuid4())
    if req.user_id:
        try:
            avatar_id = save_avatar(
                user_id=req.user_id,
                mesh_url=mesh_url,
                preview_url=preview_url,
                measurements=measurements,
                skin_tone=skin_tone,
            )
        except Exception as exc:
            logger.warning(f"Avatar save to DB failed: {exc}")

    return AvatarResponse(
        success=True,
        avatar_id=avatar_id,
        mesh_url=mesh_url,
        preview_image_url=preview_url,
        detected_measurements=DetectedMeasurements(**{
            k: measurements.get(k, 0) for k in DetectedMeasurements.__fields__
        }),
        skin_tone_hex=skin_tone,
        processing_time_ms=int((time.time() - start) * 1000),
    )


@router.post(
    "/size-recommendation",
    response_model=SizeRecommendation,
    summary="Get size + fit score for a brand",
)
async def size_recommendation(req: SizeRecommendationRequest):
    """
    Given user measurements + brand + category,
    returns recommended size and per-zone fit analysis.
    """
    try:
        result = recommend_size(
            measurements=req.measurements,
            brand=req.brand,
            category=req.category,
        )
        return result
    except Exception as exc:
        logger.error(f"Size calc error: {exc}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/brands", summary="List brands with size charts")
async def list_brands():
    """Return all brands that have size chart data."""
    import json
    from pathlib import Path
    charts_path = Path(__file__).parent.parent / "data" / "size_charts.json"
    with open(charts_path) as f:
        charts = json.load(f)
    return {
        "brands": [b for b in charts.keys() if b != "generic"],
        "total": len(charts) - 1,
    }
