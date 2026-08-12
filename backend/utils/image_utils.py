import base64
import hashlib
import io
import logging
from pathlib import Path
from typing import Optional, Tuple
from urllib.parse import urlparse

import httpx
from PIL import Image, ImageOps

logger = logging.getLogger(__name__)

# ── Download ──────────────────────────────────────────────────────────────────

async def download_image(url: str, timeout: int = 30) -> bytes:
    """Download image from URL. Returns raw bytes."""
    try:
        async with httpx.AsyncClient(timeout=timeout, follow_redirects=True) as client:
            resp = await client.get(url)
            resp.raise_for_status()
            return resp.content
    except httpx.HTTPError as e:
        logger.error(f"Failed to download image from {url}: {e}")
        raise ValueError(f"Could not download image: {e}")


def load_image_from_path(path: str) -> bytes:
    """Load image from local file path."""
    return Path(path).read_bytes()


# ── Conversion ────────────────────────────────────────────────────────────────

def bytes_to_pil(data: bytes) -> Image.Image:
    return Image.open(io.BytesIO(data)).convert("RGB")


def pil_to_bytes(img: Image.Image, fmt: str = "PNG") -> bytes:
    buf = io.BytesIO()
    img.save(buf, format=fmt)
    return buf.getvalue()


def bytes_to_base64(data: bytes) -> str:
    return base64.b64encode(data).decode("utf-8")


def base64_to_bytes(b64: str) -> bytes:
    # strip data URI prefix if present
    if "," in b64:
        b64 = b64.split(",", 1)[1]
    return base64.b64decode(b64)


def pil_to_base64(img: Image.Image, fmt: str = "PNG") -> str:
    return bytes_to_base64(pil_to_bytes(img, fmt))


def base64_to_pil(b64: str) -> Image.Image:
    return bytes_to_pil(base64_to_bytes(b64))


# ── Processing ────────────────────────────────────────────────────────────────

def resize_image(
    data: bytes,
    width: int,
    height: int,
    keep_aspect: bool = True,
) -> bytes:
    img = bytes_to_pil(data)
    if keep_aspect:
        img = ImageOps.contain(img, (width, height), Image.LANCZOS)
    else:
        img = img.resize((width, height), Image.LANCZOS)
    return pil_to_bytes(img)


def resize_for_tryon(data: bytes) -> bytes:
    """IDM-VTON works best at 768×1024."""
    return resize_image(data, 768, 1024, keep_aspect=False)


def resize_for_garment(data: bytes) -> bytes:
    """Garment image for IDM-VTON: 768×1024."""
    return resize_image(data, 768, 1024, keep_aspect=True)


def pad_to_square(img: Image.Image, color=(255, 255, 255)) -> Image.Image:
    w, h = img.size
    side = max(w, h)
    new_img = Image.new("RGB", (side, side), color)
    new_img.paste(img, ((side - w) // 2, (side - h) // 2))
    return new_img


def get_dominant_skin_tone(data: bytes) -> str:
    """
    Sample skin-tone from face region (top-center strip).
    Returns hex color string.
    """
    img = bytes_to_pil(data)
    w, h = img.size
    # crop rough face area: top 20% of image, center 40%
    face_crop = img.crop((int(w * 0.3), int(h * 0.02), int(w * 0.7), int(h * 0.22)))
    face_crop = face_crop.resize((50, 50))
    pixels = list(face_crop.getdata())
    # filter out near-white and near-black (background)
    skin_pixels = [
        p for p in pixels
        if not (p[0] > 220 and p[1] > 220 and p[2] > 220)  # not white
        and not (p[0] < 30 and p[1] < 30 and p[2] < 30)    # not black
    ]
    if not skin_pixels:
        return "#C68642"  # fallback: medium skin
    avg_r = int(sum(p[0] for p in skin_pixels) / len(skin_pixels))
    avg_g = int(sum(p[1] for p in skin_pixels) / len(skin_pixels))
    avg_b = int(sum(p[2] for p in skin_pixels) / len(skin_pixels))
    return f"#{avg_r:02X}{avg_g:02X}{avg_b:02X}"


# ── Hashing ───────────────────────────────────────────────────────────────────

def cache_key(*args: str) -> str:
    """Deterministic MD5 hash from multiple string args."""
    combined = "|".join(str(a) for a in args)
    return hashlib.md5(combined.encode()).hexdigest()


def image_hash(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


# ── Validation ────────────────────────────────────────────────────────────────

def is_valid_image_url(url: str) -> bool:
    try:
        parsed = urlparse(url)
        return parsed.scheme in ("http", "https") and bool(parsed.netloc)
    except Exception:
        return False


def get_image_dimensions(data: bytes) -> Tuple[int, int]:
    img = bytes_to_pil(data)
    return img.size   # (width, height)


def validate_image_size(data: bytes, max_mb: float = 10.0) -> None:
    size_mb = len(data) / (1024 * 1024)
    if size_mb > max_mb:
        raise ValueError(f"Image too large: {size_mb:.1f}MB (max {max_mb}MB)")
