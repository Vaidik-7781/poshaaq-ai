"""
Ethnic wear try-on router.
Handles Indian ethnic garments with special multi-layer logic:

Saree      → blouse + petticoat + saree drape (3 layers)
Lehenga    → choli (blouse) + lehenga skirt + dupatta (3 layers)
Kurta      → kurta top + optional churidar/palazzo (1–2 layers)
Sherwani   → sherwani coat + churidar (2 layers)
Salwar     → kameez + salwar + dupatta (3 layers)
Anarkali   → anarkali top + leggings (2 layers)
"""
import time
import logging
import uuid
from typing import List, Optional

from fastapi import APIRouter, HTTPException

from models.requests import (
    EthnicTryOnRequest,
    EthnicGarmentType,
    SareeDrapingStyle,
    GarmentItem,
    GarmentCategory,
)
from models.responses import EthnicTryOnResponse
from services.idm_vton import run_tryon
from services.rembg_service import prepare_garment_image
from utils.supabase_client import upload_image, save_tryon_session

logger = logging.getLogger(__name__)
router = APIRouter()

# Reference blouse/petticoat base images stored in Supabase
# These are neutral-color base layers used when user doesn't provide them
BASE_BLOUSE_URL     = "https://{SUPABASE_URL}/storage/v1/object/public/poshaaq-assets/ethnic/base_blouse.png"
BASE_PETTICOAT_URL  = "https://{SUPABASE_URL}/storage/v1/object/public/poshaaq-assets/ethnic/base_petticoat.png"
BASE_CHURIDAR_URL   = "https://{SUPABASE_URL}/storage/v1/object/public/poshaaq-assets/ethnic/base_churidar.png"

# Saree draping style descriptions for IDM-VTON garment description
DRAPING_DESCRIPTIONS = {
    SareeDrapingStyle.NIVI:          "saree in Nivi draping style, pleats tucked in front, pallu over left shoulder",
    SareeDrapingStyle.BENGALI:       "saree in Bengali style, no pleats, pallu draped twice over left shoulder",
    SareeDrapingStyle.GUJARATI:      "saree in Gujarati style, pallu draped over right shoulder in front",
    SareeDrapingStyle.MAHARASHTRIAN: "saree in Maharashtrian Nauvari style, saree worn like dhoti",
    SareeDrapingStyle.KASHMIRI:      "saree in Kashmiri style, wrapped loosely with pallu pinned",
}


@router.post(
    "/tryon",
    response_model=EthnicTryOnResponse,
    summary="Ethnic garment virtual try-on",
)
async def ethnic_tryon(req: EthnicTryOnRequest):
    """
    Ethnic wear try-on with multi-layer garment support.

    - Saree: applies blouse → petticoat → saree drape (3 IDM-VTON calls)
    - Lehenga: choli → lehenga skirt → dupatta (3 calls)
    - Kurta: single or dual-layer (1–2 calls)
    - Sherwani: 2-layer (2 calls)
    """
    start = time.time()

    try:
        result_url, layers = await _route_ethnic(req)
    except Exception as exc:
        logger.error(f"Ethnic try-on failed: {exc}", exc_info=True)
        raise HTTPException(status_code=502, detail=f"Ethnic try-on failed: {exc}")

    if req.user_id:
        save_tryon_session(
            user_id=req.user_id,
            outfit_items=[{"url": req.garment_image_url, "type": req.garment_type}],
            result_url=result_url,
            pose="front",
        )

    return EthnicTryOnResponse(
        success=True,
        result_image_url=result_url,
        garment_type=req.garment_type,
        draping_style=req.draping_style,
        layers_applied=layers,
        processing_time_ms=int((time.time() - start) * 1000),
    )


async def _route_ethnic(req: EthnicTryOnRequest):
    """Route to correct ethnic try-on pipeline."""
    g_type = req.garment_type

    if g_type == EthnicGarmentType.SAREE:
        return await _saree_pipeline(req)
    elif g_type == EthnicGarmentType.LEHENGA:
        return await _lehenga_pipeline(req)
    elif g_type in (EthnicGarmentType.KURTA, EthnicGarmentType.ANARKALI):
        return await _kurta_pipeline(req)
    elif g_type == EthnicGarmentType.SHERWANI:
        return await _sherwani_pipeline(req)
    elif g_type == EthnicGarmentType.SALWAR:
        return await _salwar_pipeline(req)
    else:
        # generic single-layer fallback
        url = await run_tryon(
            person_image_url=req.person_image_url,
            garment_image_url=req.garment_image_url,
            garment_description="Indian ethnic clothing",
        )
        return url, 1


# ── Saree ─────────────────────────────────────────────────────────────────────

async def _saree_pipeline(req: EthnicTryOnRequest):
    """3-layer: blouse → petticoat → saree"""
    draping_desc = DRAPING_DESCRIPTIONS.get(
        req.draping_style or SareeDrapingStyle.NIVI,
        DRAPING_DESCRIPTIONS[SareeDrapingStyle.NIVI],
    )

    # Layer 1: Blouse
    blouse_url = req.blouse_image_url or BASE_BLOUSE_URL
    after_blouse = await run_tryon(
        person_image_url=req.person_image_url,
        garment_image_url=blouse_url,
        garment_description="saree blouse, fitted short top",
    )
    logger.debug("Saree layer 1 (blouse) done")

    # Layer 2: Petticoat
    after_petticoat = await run_tryon(
        person_image_url=after_blouse,
        garment_image_url=BASE_PETTICOAT_URL,
        garment_description="saree petticoat, long underskirt in matching color",
    )
    logger.debug("Saree layer 2 (petticoat) done")

    # Layer 3: Saree drape
    # Clean garment image for best draping results
    saree_bytes = await prepare_garment_image(req.garment_image_url)
    saree_clean = upload_image(saree_bytes, "ethnic/clean", f"{uuid.uuid4().hex}.png")

    final_url = await run_tryon(
        person_image_url=after_petticoat,
        garment_image_url=saree_clean,
        garment_description=draping_desc,
        denoise_steps=40,    # more steps for complex draping
    )
    logger.debug("Saree layer 3 (drape) done")

    return final_url, 3


# ── Lehenga ───────────────────────────────────────────────────────────────────

async def _lehenga_pipeline(req: EthnicTryOnRequest):
    """3-layer: choli → lehenga skirt → dupatta"""
    choli_url = req.blouse_image_url or BASE_BLOUSE_URL

    after_choli = await run_tryon(
        person_image_url=req.person_image_url,
        garment_image_url=choli_url,
        garment_description="lehenga choli, embroidered fitted blouse",
    )

    after_lehenga = await run_tryon(
        person_image_url=after_choli,
        garment_image_url=req.garment_image_url,
        garment_description="lehenga skirt, flared embroidered skirt",
        denoise_steps=35,
    )

    if req.dupatta_image_url:
        final_url = await run_tryon(
            person_image_url=after_lehenga,
            garment_image_url=req.dupatta_image_url,
            garment_description="dupatta draped over shoulder",
        )
        return final_url, 3
    return after_lehenga, 2


# ── Kurta / Anarkali ──────────────────────────────────────────────────────────

async def _kurta_pipeline(req: EthnicTryOnRequest):
    """1–2 layers: kurta + optional churidar/palazzo"""
    desc = (
        "anarkali kurta, long flared Indian tunic with floral embroidery"
        if req.garment_type == EthnicGarmentType.ANARKALI
        else "kurta, Indian long tunic with embroidery"
    )

    after_kurta = await run_tryon(
        person_image_url=req.person_image_url,
        garment_image_url=req.garment_image_url,
        garment_description=desc,
    )

    # dupatta / dupatta layer
    if req.dupatta_image_url:
        final_url = await run_tryon(
            person_image_url=after_kurta,
            garment_image_url=req.dupatta_image_url,
            garment_description="dupatta, Indian scarf draped over shoulder",
        )
        return final_url, 2

    return after_kurta, 1


# ── Sherwani ──────────────────────────────────────────────────────────────────

async def _sherwani_pipeline(req: EthnicTryOnRequest):
    """2 layers: churidar → sherwani coat"""
    after_churidar = await run_tryon(
        person_image_url=req.person_image_url,
        garment_image_url=BASE_CHURIDAR_URL,
        garment_description="churidar, fitted Indian trousers",
    )

    final_url = await run_tryon(
        person_image_url=after_churidar,
        garment_image_url=req.garment_image_url,
        garment_description="sherwani, long Indian formal coat with embroidery",
        denoise_steps=40,
    )
    return final_url, 2


# ── Salwar Kameez ─────────────────────────────────────────────────────────────

async def _salwar_pipeline(req: EthnicTryOnRequest):
    """2–3 layers: kameez + salwar + dupatta"""
    after_kameez = await run_tryon(
        person_image_url=req.person_image_url,
        garment_image_url=req.garment_image_url,
        garment_description="kameez, Indian tunic top with embroidery",
    )

    after_salwar = await run_tryon(
        person_image_url=after_kameez,
        garment_image_url=BASE_CHURIDAR_URL,
        garment_description="salwar, loose Indian trousers",
    )

    if req.dupatta_image_url:
        final_url = await run_tryon(
            person_image_url=after_salwar,
            garment_image_url=req.dupatta_image_url,
            garment_description="dupatta draped across shoulders",
        )
        return final_url, 3

    return after_salwar, 2


# ── Draping styles listing ────────────────────────────────────────────────────

@router.get("/draping-styles", summary="List available saree draping styles")
async def draping_styles():
    return {
        "styles": [
            {"id": style.value, "name": style.value.title(), "description": desc}
            for style, desc in DRAPING_DESCRIPTIONS.items()
        ]
    }


@router.get("/garment-types", summary="List supported ethnic garment types")
async def garment_types():
    return {
        "types": [
            {"id": "saree",    "layers": 3, "description": "Saree with blouse and petticoat"},
            {"id": "lehenga",  "layers": 3, "description": "Lehenga with choli and dupatta"},
            {"id": "kurta",    "layers": 2, "description": "Kurta with optional dupatta"},
            {"id": "sherwani", "layers": 2, "description": "Sherwani with churidar"},
            {"id": "salwar",   "layers": 3, "description": "Salwar kameez with dupatta"},
            {"id": "anarkali", "layers": 2, "description": "Anarkali with leggings"},
        ]
    }
