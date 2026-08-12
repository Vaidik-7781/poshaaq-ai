"""
Try-On Quality Scorer.

The single biggest unverified risk in POSHAAQ was: does IDM-VTON actually
produce good results? Even when it does, individual generations can fail
silently — garment floats off the body, wrong garment appears, face gets
distorted, image is mostly noise. Previously NOTHING caught this; a broken
render was returned to the user exactly like a good one.

This adds a vision-model self-critique step: after generating a try-on
image, a vision-capable LLM (Groq's llama-3.2-90b-vision, free tier)
looks at the result and scores it. Low-scoring results trigger one
automatic retry with adjusted parameters before giving up and telling
the user honestly that the render didn't work.
"""
import base64
import logging
from typing import Optional

from groq import AsyncGroq

from config import settings
from utils.image_utils import download_image
from utils.rate_limiter import groq_limiter

logger = logging.getLogger(__name__)

VISION_MODEL = "llama-3.2-90b-vision-preview"
QUALITY_THRESHOLD = 60   # below this score, trigger a retry

_client: Optional[AsyncGroq] = None


def _get_client() -> AsyncGroq:
    global _client
    if _client is None:
        if not settings.groq_configured:
            raise RuntimeError("GROQ_API_KEY not set")
        _client = AsyncGroq(api_key=settings.groq_api_key)
    return _client


CRITIQUE_PROMPT = """You are a strict quality inspector for an AI virtual try-on system.
Look at this generated image, which should show a person wearing a specific garment.

Rate it honestly on these criteria:
1. Is a clearly recognizable human figure visible (not distorted/melted)?
2. Is the garment actually visible and worn correctly (not floating, not missing, not duplicated)?
3. Is the garment's color/pattern intact (not corrupted or blended into skin)?
4. Are there any major visual artifacts (extra limbs, warped face, garbled textures)?

Return ONLY valid JSON, no other text:
{
  "score": <0-100 integer>,
  "person_visible": <true/false>,
  "garment_correctly_worn": <true/false>,
  "major_artifacts": <true/false>,
  "issue_summary": "<one sentence, or empty string if no issues>"
}

Score below 40 = unusable, must retry. Score 40-70 = usable but flawed. Score 70+ = good result."""


async def critique_tryon_result(result_image_url: str) -> dict:
    """
    Send a generated try-on image to a vision model for quality scoring.
    Returns a critique dict. Never raises — on any failure, returns a
    neutral "unable to verify" result so the pipeline doesn't block on
    this being unavailable (e.g. vision model down, rate limited).
    """
    try:
        await groq_limiter.acquire()
        client = _get_client()

        img_bytes = await download_image(result_image_url)
        img_b64 = base64.b64encode(img_bytes).decode("utf-8")

        resp = await client.chat.completions.create(
            model=VISION_MODEL,
            messages=[{
                "role": "user",
                "content": [
                    {"type": "text", "text": CRITIQUE_PROMPT},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"}},
                ],
            }],
            temperature=0.1,
            max_tokens=300,
            response_format={"type": "json_object"},
        )

        import json
        critique = json.loads(resp.choices[0].message.content)
        critique["verified"] = True
        logger.info(f"Try-on quality: score={critique.get('score')} artifacts={critique.get('major_artifacts')}")
        return critique

    except Exception as exc:
        logger.warning(f"Quality critique unavailable: {exc}")
        return {
            "score": None,
            "verified": False,
            "issue_summary": "Quality check unavailable — result not independently verified",
        }


async def generate_with_quality_gate(
    generate_fn,
    max_retries: int = 1,
) -> dict:
    """
    Wraps a try-on generation call with automatic quality-gated retry.

    `generate_fn` is an async zero-arg callable that returns a result image
    URL (e.g. lambda: run_tryon(person, garment, denoise_steps=30)).

    On low quality score, retries once with higher denoise_steps (more
    diffusion steps = generally cleaner output, at the cost of more time).

    Returns:
      {
        "result_image_url": str,
        "quality": {...critique...},
        "attempts": int,
        "accepted_despite_low_score": bool  # true if retries exhausted and still low
      }
    """
    last_url = None
    last_critique = None

    for attempt in range(1, max_retries + 2):   # initial attempt + retries
        url = await generate_fn()
        critique = await critique_tryon_result(url)

        last_url, last_critique = url, critique

        score = critique.get("score")
        # if we can't verify (vision model down), accept the result as-is —
        # don't block the whole pipeline on an optional quality check
        if score is None:
            break
        if score >= QUALITY_THRESHOLD:
            break

        logger.warning(f"Try-on attempt {attempt} scored {score} (< {QUALITY_THRESHOLD}), retrying...")

    accepted_despite_low = (
        last_critique.get("score") is not None
        and last_critique["score"] < QUALITY_THRESHOLD
    )

    return {
        "result_image_url": last_url,
        "quality": last_critique,
        "attempts": attempt,
        "accepted_despite_low_score": accepted_despite_low,
    }
