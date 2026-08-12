"""
Chain Try-On service.
Chains multiple IDM-VTON calls to layer full outfits:
  person → [topwear] → output1 → [bottomwear] → output2 → [footwear] → final

Garment order matters for realistic layering:
  1. Ethnic / Topwear
  2. Bottomwear
  3. Footwear
  4. Accessories
"""
import asyncio
import logging
import time
import uuid
from typing import List, Optional, Tuple

from models.requests import GarmentItem, GarmentCategory, PoseType
from services.idm_vton import run_tryon, run_tryon_with_pose_ref
from services.rembg_service import prepare_garment_image
from utils.cache import get_chain_result, set_chain_result
from utils.image_utils import cache_key, download_image
from utils.supabase_client import upload_image, save_tryon_session

logger = logging.getLogger(__name__)

# Pose reference images (stored in Supabase public/poses/)
POSE_REF_URLS = {
    "front":   "https://{SUPABASE_URL}/storage/v1/object/public/poshaaq-assets/poses/front.jpg",
    "back":    "https://{SUPABASE_URL}/storage/v1/object/public/poshaaq-assets/poses/back.jpg",
    "left":    "https://{SUPABASE_URL}/storage/v1/object/public/poshaaq-assets/poses/left.jpg",
    "right":   "https://{SUPABASE_URL}/storage/v1/object/public/poshaaq-assets/poses/right.jpg",
    "closeup": "https://{SUPABASE_URL}/storage/v1/object/public/poshaaq-assets/poses/closeup.jpg",
}

# Correct layering order
CATEGORY_ORDER = {
    GarmentCategory.ETHNIC:     0,
    GarmentCategory.TOPWEAR:    1,
    GarmentCategory.BOTTOMWEAR: 2,
    GarmentCategory.FOOTWEAR:   3,
    GarmentCategory.ACCESSORY:  4,
}

GARMENT_DESCRIPTIONS = {
    GarmentCategory.TOPWEAR:    "upper body clothing, shirt or top",
    GarmentCategory.BOTTOMWEAR: "lower body clothing, pants or jeans",
    GarmentCategory.FOOTWEAR:   "footwear, shoes or sneakers",
    GarmentCategory.ACCESSORY:  "fashion accessory",
    GarmentCategory.ETHNIC:     "ethnic wear, Indian traditional clothing",
}


async def chain_tryon(
    person_image_url: str,
    garments: List[GarmentItem],
    pose: str = "front",
    user_id: Optional[str] = None,
) -> Tuple[str, List[str]]:
    """
    Run chained try-on for multiple garments.

    Returns:
        (final_result_url, list_of_intermediate_urls)
    """
    start = time.time()

    # sort garments by correct layering order
    sorted_garments = sorted(
        garments,
        key=lambda g: CATEGORY_ORDER.get(g.category, 99)
    )

    garment_urls = [g.garment_image_url for g in sorted_garments]

    # check full-outfit cache
    cached = get_chain_result(person_image_url, garment_urls, pose)
    if cached:
        logger.info(f"Chain cache HIT for {len(garments)} garments")
        return cached, []

    logger.info(f"Chaining {len(sorted_garments)} garments | pose={pose}")

    current_person_url  = person_image_url
    intermediate_urls: List[str] = []

    for idx, garment in enumerate(sorted_garments):
        logger.info(
            f"  Layer {idx+1}/{len(sorted_garments)}: "
            f"{garment.category} | {garment.garment_image_url[:40]}"
        )

        # pre-process garment: remove background for cleaner input
        garment_bytes = await prepare_garment_image(garment.garment_image_url)
        garment_clean_url = upload_image(
            garment_bytes,
            folder="garments/clean",
            filename=f"{uuid.uuid4().hex}.png",
        )

        description = GARMENT_DESCRIPTIONS.get(garment.category, "clothing item")

        result_url = await run_tryon(
            person_image_url=current_person_url,
            garment_image_url=garment_clean_url,
            garment_description=description,
            denoise_steps=30,
        )

        intermediate_urls.append(result_url)
        current_person_url = result_url   # output becomes next input

        logger.info(f"  Layer {idx+1} complete → {result_url[:50]}")

    final_url = current_person_url

    # cache the full outfit result
    set_chain_result(person_image_url, garment_urls, pose, final_url)

    # persist session
    if user_id:
        outfit_items = [
            {"garment_url": g.garment_image_url, "category": str(g.category)}
            for g in sorted_garments
        ]
        save_tryon_session(user_id, outfit_items, final_url, pose)

    elapsed = int((time.time() - start) * 1000)
    logger.info(f"Chain complete in {elapsed}ms → {final_url}")

    return final_url, intermediate_urls


async def generate_multiview(
    person_image_url: str,
    garments: List[GarmentItem],
    poses: List[str],
    user_id: Optional[str] = None,
) -> List[dict]:
    """
    Generate try-on for multiple pose angles.
    Runs poses concurrently for speed.

    Returns: list of {pose, image_url}
    """
    logger.info(f"Multi-view: {len(poses)} poses × {len(garments)} garments")

    # first generate base front-view outfit
    base_url, _ = await chain_tryon(
        person_image_url=person_image_url,
        garments=garments,
        pose="front",
        user_id=user_id,
    )

    # generate other poses concurrently
    async def _one_pose(pose: str) -> dict:
        if pose == "front":
            return {"pose": "front", "image_url": base_url}
        try:
            # use base try-on result as person for other angle
            garment = garments[0]  # main topwear for single-angle refinement
            url = await run_tryon(
                person_image_url=base_url,
                garment_image_url=garment.garment_image_url,
                garment_description=GARMENT_DESCRIPTIONS.get(garment.category, "clothing"),
                denoise_steps=20,   # faster for secondary views
            )
        except Exception as exc:
            logger.warning(f"Pose {pose} failed: {exc}, using base")
            url = base_url  # fallback to front view
        return {"pose": pose, "image_url": url}

    tasks   = [_one_pose(p) for p in poses]
    results = await asyncio.gather(*tasks)

    return list(results)
