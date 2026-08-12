"""
Background removal using rembg (U2Net).
Runs locally — no API key needed, completely free.
"""
import asyncio
import logging
import uuid
from typing import Optional

from rembg import remove
from PIL import Image
import io

from utils.image_utils import download_image, bytes_to_pil, pil_to_bytes
from utils.supabase_client import upload_image

logger = logging.getLogger(__name__)


async def remove_background(
    image_url: str,
    output_format: str = "PNG",
) -> str:
    """
    Remove background from image at URL.
    Returns public URL of result (PNG with transparency) stored in Supabase.
    """
    logger.info(f"Background removal: {image_url[:60]}")

    img_bytes = await download_image(image_url)

    # rembg is CPU-bound — run in thread pool
    result_bytes = await asyncio.to_thread(_run_rembg, img_bytes, output_format)

    filename   = f"{uuid.uuid4().hex}.png"
    result_url = upload_image(result_bytes, folder="backgrounds", filename=filename, content_type="image/png")

    logger.info(f"Background removed → {result_url}")
    return result_url


def _run_rembg(img_bytes: bytes, output_format: str) -> bytes:
    """
    Synchronous rembg call.
    rembg.remove() accepts bytes and returns PNG bytes with alpha channel.
    """
    result = remove(img_bytes)

    if output_format.upper() == "PNG":
        return result

    # convert to JPEG (white background)
    img = Image.open(io.BytesIO(result)).convert("RGBA")
    background = Image.new("RGBA", img.size, (255, 255, 255, 255))
    background.paste(img, mask=img.split()[3])
    final = background.convert("RGB")

    buf = io.BytesIO()
    final.save(buf, format="JPEG", quality=92)
    return buf.getvalue()


async def remove_background_from_bytes(img_bytes: bytes) -> bytes:
    """
    Remove background from raw bytes (no upload).
    Returns PNG bytes with transparency.
    Used internally by chain_tryon for garment images.
    """
    return await asyncio.to_thread(_run_rembg, img_bytes, "PNG")


async def prepare_garment_image(garment_url: str) -> bytes:
    """
    Download garment image + remove background.
    Returns cleaned garment bytes ready for IDM-VTON.
    """
    raw = await download_image(garment_url)
    return await asyncio.to_thread(_run_rembg, raw, "PNG")
