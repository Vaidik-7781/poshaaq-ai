"""
Content Moderation Service.

Checks uploaded photos and garment images for inappropriate content
BEFORE they enter the try-on pipeline. Two-tier approach:

  1. Free local check: NudeNet (open-source, runs on CPU, no API cost)
  2. Optional cloud fallback: if NudeNet is uncertain, can route to a
     paid API (commented out below) — not required for V1.

Called from:
  - avatar router (before processing a user's uploaded photo)
  - wardrobe router (before processing a wardrobe item photo)
  - tryon router (optionally, before processing garment images from
    untrusted sources e.g. user-submitted URLs)
"""
import asyncio
import logging
from typing import Optional

from utils.image_utils import download_image, bytes_to_pil

logger = logging.getLogger(__name__)

_detector = None
NSFW_THRESHOLD = 0.6   # confidence above this → reject


class ModerationResult:
    def __init__(self, is_safe: bool, reason: Optional[str] = None, confidence: float = 0.0):
        self.is_safe    = is_safe
        self.reason     = reason
        self.confidence = confidence

    def to_dict(self) -> dict:
        return {"is_safe": self.is_safe, "reason": self.reason, "confidence": self.confidence}


def _get_detector():
    """Lazy-load NudeNet detector (avoids slow import on every cold start)."""
    global _detector
    if _detector is None:
        try:
            from nudenet import NudeDetector
            _detector = NudeDetector()
        except ImportError:
            logger.warning(
                "nudenet not installed — moderation will fall back to "
                "allow-all. Run: pip install nudenet"
            )
            _detector = False
    return _detector


async def check_image_url(url: str) -> ModerationResult:
    """
    Download and moderate an image by URL.
    Returns ModerationResult — caller should check `.is_safe` before proceeding.
    """
    try:
        img_bytes = await download_image(url)
        return await check_image_bytes(img_bytes)
    except Exception as exc:
        logger.error(f"Moderation check failed (download error): {exc}")
        # fail closed on download errors for uploaded photos, fail open is
        # also defensible — choosing fail-open here since download failures
        # are usually network issues, not malicious payloads
        return ModerationResult(is_safe=True, reason="moderation_skipped_download_error")


async def check_image_bytes(img_bytes: bytes) -> ModerationResult:
    """
    Run NSFW detection on raw image bytes.
    CPU-bound — runs in thread pool.
    """
    detector = _get_detector()

    if detector is False:
        # nudenet not installed — allow through with a logged warning
        logger.warning("Moderation check skipped — nudenet not available")
        return ModerationResult(is_safe=True, reason="moderation_unavailable")

    try:
        result = await asyncio.to_thread(_run_detection, img_bytes, detector)
        return result
    except Exception as exc:
        logger.error(f"NudeNet detection failed: {exc}")
        return ModerationResult(is_safe=True, reason="moderation_error")


def _run_detection(img_bytes: bytes, detector) -> ModerationResult:
    import tempfile
    from pathlib import Path

    with tempfile.NamedTemporaryFile(suffix=".jpg", delete=True) as tmp:
        tmp.write(img_bytes)
        tmp.flush()
        detections = detector.detect(tmp.name)

    # NudeNet returns list of {class, score, box}
    # Classes like 'EXPOSED_BREAST_F', 'EXPOSED_GENITALIA_F', etc. are unsafe
    UNSAFE_CLASSES = {
        "EXPOSED_BREAST_F", "EXPOSED_GENITALIA_F", "EXPOSED_GENITALIA_M",
        "EXPOSED_BUTTOCKS", "EXPOSED_ANUS",
    }

    max_unsafe_score = 0.0
    flagged_class = None

    for det in detections:
        cls   = det.get("class", "")
        score = det.get("score", 0.0)
        if cls in UNSAFE_CLASSES and score > max_unsafe_score:
            max_unsafe_score = score
            flagged_class    = cls

    if max_unsafe_score >= NSFW_THRESHOLD:
        return ModerationResult(
            is_safe=False,
            reason=f"Detected: {flagged_class}",
            confidence=max_unsafe_score,
        )

    return ModerationResult(is_safe=True, confidence=max_unsafe_score)


async def moderate_or_raise(url: str) -> None:
    """
    Convenience wrapper: check image, raise HTTPException if unsafe.
    Use this directly in router functions before processing user uploads.
    """
    from fastapi import HTTPException

    result = await check_image_url(url)
    if not result.is_safe:
        logger.warning(f"Moderation REJECTED image: {result.reason} (confidence={result.confidence:.2f})")
        raise HTTPException(
            status_code=422,
            detail="This image was flagged as inappropriate and cannot be processed. "
                   "Please upload a different photo.",
        )
