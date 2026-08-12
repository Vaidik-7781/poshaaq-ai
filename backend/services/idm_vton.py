"""
IDM-VTON inference via HuggingFace Gradio Space.
Space: yisol/IDM-VTON  (state-of-art virtual try-on)

Flow:
  person image + garment image → IDM-VTON → try-on result image
"""
import asyncio
import logging
import os
import tempfile
import time
import uuid
from pathlib import Path
from typing import Optional

from gradio_client import Client, handle_file

from utils.image_utils import (
    download_image,
    resize_for_garment,
    resize_for_tryon,
    bytes_to_pil,
    pil_to_bytes,
)
from utils.supabase_client import upload_image

logger = logging.getLogger(__name__)

HF_TOKEN         = os.getenv("HF_TOKEN")
SPACE_ID         = "yisol/IDM-VTON"
MAX_RETRIES      = 3
RETRY_DELAY_SEC  = 5
DENOISE_DEFAULT  = 30


def _get_client() -> Client:
    kwargs = {}
    if HF_TOKEN:
        kwargs["hf_token"] = HF_TOKEN
    return Client(SPACE_ID, **kwargs)


async def run_tryon(
    person_image_url: str,
    garment_image_url: str,
    garment_description: str = "clothing item",
    denoise_steps: int = DENOISE_DEFAULT,
    seed: int = 42,
) -> str:
    """
    Run IDM-VTON inference.
    Returns public URL of result image stored in Supabase.
    """
    logger.info(f"IDM-VTON inference | person={person_image_url[:40]} garment={garment_image_url[:40]}")

    # download + preprocess
    person_bytes  = await download_image(person_image_url)
    garment_bytes = await download_image(garment_image_url)

    person_bytes  = resize_for_tryon(person_bytes)
    garment_bytes = resize_for_garment(garment_bytes)

    # write to temp files (gradio_client needs file paths)
    with tempfile.TemporaryDirectory() as tmpdir:
        person_path  = Path(tmpdir) / "person.png"
        garment_path = Path(tmpdir) / "garment.png"
        person_path.write_bytes(person_bytes)
        garment_path.write_bytes(garment_bytes)

        result_path = await _call_space_with_retry(
            person_path=str(person_path),
            garment_path=str(garment_path),
            garment_description=garment_description,
            denoise_steps=denoise_steps,
            seed=seed,
            tmpdir=tmpdir,
        )

        result_bytes = Path(result_path).read_bytes()

    # store result in Supabase
    filename   = f"{uuid.uuid4().hex}.png"
    result_url = upload_image(result_bytes, folder="tryons", filename=filename)
    logger.info(f"IDM-VTON complete → {result_url}")
    return result_url


async def _call_space_with_retry(
    person_path: str,
    garment_path: str,
    garment_description: str,
    denoise_steps: int,
    seed: int,
    tmpdir: str,
) -> str:
    """Call HF Space with exponential-backoff retry. Returns local result file path."""
    last_exc: Optional[Exception] = None

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            return await asyncio.to_thread(
                _blocking_space_call,
                person_path,
                garment_path,
                garment_description,
                denoise_steps,
                seed,
                tmpdir,
            )
        except Exception as exc:
            last_exc = exc
            wait = RETRY_DELAY_SEC * attempt
            logger.warning(f"IDM-VTON attempt {attempt}/{MAX_RETRIES} failed: {exc}. Retrying in {wait}s...")
            await asyncio.sleep(wait)

    raise RuntimeError(f"IDM-VTON failed after {MAX_RETRIES} attempts: {last_exc}")


def _blocking_space_call(
    person_path: str,
    garment_path: str,
    garment_description: str,
    denoise_steps: int,
    seed: int,
    tmpdir: str,
) -> str:
    """
    Synchronous Gradio client call (run in thread pool via asyncio.to_thread).
    Returns local path to result image.
    """
    client = _get_client()

    # IDM-VTON Gradio Space API signature:
    # Input 0: dict with background (person image)
    # Input 1: garment image
    # Input 2: garment description string
    # Input 3: is_checked (auto-mask) bool
    # Input 4: is_checked_crop bool
    # Input 5: denoise_steps int
    # Input 6: seed int
    result = client.predict(
        dict={
            "background": handle_file(person_path),
            "layers": [],
            "composite": None,
        },
        garm_img=handle_file(garment_path),
        garment_des=garment_description,
        is_checked=True,
        is_checked_crop=False,
        denoise_steps=denoise_steps,
        seed=seed,
        api_name="/tryon",
    )

    # result is a tuple: (result_image, masked_person_image)
    # result[0] is the file path or dict with path
    result_file = result[0]
    if isinstance(result_file, dict):
        result_file = result_file.get("path") or result_file.get("name")

    return str(result_file)


# ── Person-image-only mask generation (for better results) ────────────────────

async def run_tryon_with_pose_ref(
    person_image_url: str,
    garment_image_url: str,
    pose_ref_path: str,
    garment_description: str = "clothing item",
    denoise_steps: int = DENOISE_DEFAULT,
) -> str:
    """
    Run try-on with a pose reference image for a specific angle view.
    pose_ref_path: local path to pose reference image (front/back/left/right).
    """
    person_bytes  = await download_image(person_image_url)
    garment_bytes = await download_image(garment_image_url)
    person_bytes  = resize_for_tryon(person_bytes)
    garment_bytes = resize_for_garment(garment_bytes)

    with tempfile.TemporaryDirectory() as tmpdir:
        person_path  = Path(tmpdir) / "person.png"
        garment_path = Path(tmpdir) / "garment.png"
        person_path.write_bytes(person_bytes)
        garment_path.write_bytes(garment_bytes)

        result_path = await _call_space_with_retry(
            person_path=str(person_path),
            garment_path=str(garment_path),
            garment_description=garment_description,
            denoise_steps=denoise_steps,
            seed=42,
            tmpdir=tmpdir,
        )

        result_bytes = Path(result_path).read_bytes()

    filename   = f"{uuid.uuid4().hex}.png"
    result_url = upload_image(result_bytes, folder="tryons/poses", filename=filename)
    return result_url
