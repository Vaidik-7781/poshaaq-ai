"""
Replicate.com fallback for IDM-VTON inference.
Used when HuggingFace rate limit (30 req/hr) is hit.
Replicate free trial gives ~$5 credit (~50 try-on calls).

Model: cuuupid/idm-vton on Replicate
"""
import asyncio
import logging
import time
import uuid
from typing import Optional

import replicate

from config import settings
from utils.image_utils import download_image, resize_for_tryon, resize_for_garment
from utils.rate_limiter import replicate_limiter
from utils.supabase_client import upload_image

logger = logging.getLogger(__name__)


def _get_client() -> replicate.Client:
    if not settings.replicate_configured:
        raise RuntimeError("REPLICATE_API_TOKEN not set")
    return replicate.Client(api_token=settings.replicate_api_token)


async def run_tryon_replicate(
    person_image_url: str,
    garment_image_url: str,
    garment_description: str = "clothing item",
    category: str = "upper_body",
) -> str:
    """
    Run IDM-VTON on Replicate.
    Returns public URL of result image stored in Supabase.
    """
    logger.info(f"Replicate IDM-VTON | person={person_image_url[:40]}")

    await replicate_limiter.acquire()

    # download + resize
    person_bytes  = await download_image(person_image_url)
    garment_bytes = await download_image(garment_image_url)
    person_bytes  = resize_for_tryon(person_bytes)
    garment_bytes = resize_for_garment(garment_bytes)

    # map category string to replicate expected value
    category_map = {
        "topwear":    "upper_body",
        "bottomwear": "lower_body",
        "footwear":   "dresses",     # closest available
        "ethnic":     "upper_body",
        "accessory":  "upper_body",
    }
    rep_category = category_map.get(category.lower(), "upper_body")

    result_url = await asyncio.to_thread(
        _blocking_replicate_call,
        person_bytes,
        garment_bytes,
        garment_description,
        rep_category,
    )

    logger.info(f"Replicate complete → {result_url[:50]}")
    return result_url


def _blocking_replicate_call(
    person_bytes: bytes,
    garment_bytes: bytes,
    garment_description: str,
    category: str,
) -> str:
    import io
    client = _get_client()

    output = client.run(
        settings.replicate_vton_model,
        input={
            "human_img":     io.BytesIO(person_bytes),
            "garm_img":      io.BytesIO(garment_bytes),
            "garment_des":   garment_description,
            "category":      category,
            "is_checked":    True,
            "is_checked_crop": False,
            "denoise_steps": 30,
            "seed":          42,
        },
    )

    # output is a FileOutput or URL string
    if hasattr(output, "url"):
        result_url_str = output.url
    elif isinstance(output, list):
        result_url_str = str(output[0])
    else:
        result_url_str = str(output)

    # download result and store in our Supabase (replicate URLs expire)
    import httpx
    resp = httpx.get(result_url_str, timeout=60)
    resp.raise_for_status()

    filename   = f"{uuid.uuid4().hex}.png"
    stored_url = upload_image(resp.content, folder="tryons/replicate", filename=filename)
    return stored_url
