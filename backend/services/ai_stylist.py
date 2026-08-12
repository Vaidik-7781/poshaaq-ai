"""
AI Stylist service powered by Groq (llama-3.1-8b-instant).
Free tier: 14,400 requests/day.

Features:
- Occasion-based outfit suggestion from available products
- Weather-aware recommendations
- Body-type style advice
- Ethnic wear suggestions
- Returns structured JSON — directly maps to product IDs
"""
import json
import logging
from typing import Optional

from groq import AsyncGroq

from config import settings
from utils.rate_limiter import groq_limiter

logger = logging.getLogger(__name__)

_client: Optional[AsyncGroq] = None


def _get_client() -> AsyncGroq:
    global _client
    if _client is None:
        if not settings.groq_configured:
            raise RuntimeError("GROQ_API_KEY not set")
        _client = AsyncGroq(api_key=settings.groq_api_key)
    return _client


# ── System prompt ─────────────────────────────────────────────────────────────

STYLIST_SYSTEM_PROMPT = """You are POSHAAQ AI Stylist — an expert Indian fashion stylist.
You help users build complete outfit combinations from a product catalog.

Rules:
- Always return valid JSON only. No markdown, no explanation outside JSON.
- Suggest products only from the provided catalog (use exact product IDs).
- Consider body type, skin tone, occasion, and weather when available.
- For ethnic wear occasions (wedding, festival), prioritize ethnic options.
- Give specific, actionable style tips.
- Return null for a category if no suitable product exists in catalog.

Response format:
{
  "top_id": "product_id or null",
  "bottom_id": "product_id or null",
  "shoes_id": "product_id or null",
  "accessory_id": "product_id or null",
  "occasion_tip": "brief style tip for this occasion",
  "color_story": "color palette explanation",
  "confidence": 0.0-1.0
}"""


# ── Main suggest function ─────────────────────────────────────────────────────

async def suggest_outfit(
    occasion: str,
    available_products: list[dict],
    measurements: Optional[dict] = None,
    weather: Optional[dict] = None,
    gender: str = "male",
    skin_tone: Optional[str] = None,
    user_preferences: Optional[dict] = None,
) -> dict:
    """
    Generate outfit suggestion for a given occasion.

    Args:
        occasion: e.g. "college", "date_night", "wedding", "gym", "office"
        available_products: list of product dicts from Supabase
        measurements: body measurements dict
        weather: {temp_c, condition, city, date}
        gender: "male" | "female"
        skin_tone: hex color of user's skin tone
        user_preferences: {style, colors, brands}

    Returns:
        dict with product IDs and styling advice
    """
    await groq_limiter.acquire()

    # build catalog summary (keep tokens low — don't send all 44k products)
    catalog_summary = _build_catalog_summary(available_products, gender)

    prompt = _build_prompt(
        occasion=occasion,
        catalog=catalog_summary,
        measurements=measurements,
        weather=weather,
        gender=gender,
        skin_tone=skin_tone,
        preferences=user_preferences,
    )

    client = _get_client()

    try:
        resp = await client.chat.completions.create(
            model=settings.groq_model,
            messages=[
                {"role": "system", "content": STYLIST_SYSTEM_PROMPT},
                {"role": "user",   "content": prompt},
            ],
            temperature=0.7,
            max_tokens=512,
            response_format={"type": "json_object"},
        )

        raw = resp.choices[0].message.content
        result = json.loads(raw)
        logger.info(f"AI Stylist: suggested outfit for '{occasion}' | confidence={result.get('confidence')}")
        return result

    except json.JSONDecodeError as e:
        logger.error(f"Groq returned invalid JSON: {e}")
        return _fallback_suggestion(available_products, gender)
    except Exception as e:
        logger.error(f"Groq API error: {e}", exc_info=True)
        return _fallback_suggestion(available_products, gender)


async def get_body_type_advice(
    measurements: dict,
    gender: str = "male",
) -> dict:
    """Return body-type-specific styling tips."""
    await groq_limiter.acquire()
    client = _get_client()

    prompt = f"""
User measurements:
- Height: {measurements.get('height_cm', 'unknown')} cm
- Chest: {measurements.get('chest_cm', 'unknown')} cm
- Waist: {measurements.get('waist_cm', 'unknown')} cm
- Hip: {measurements.get('hip_cm', 'unknown')} cm
- Shoulder: {measurements.get('shoulder_width_cm', 'unknown')} cm
- Gender: {gender}

Identify body type (e.g. athletic, pear, apple, rectangle, hourglass for female / athletic, slim, broad, average for male).
Give 3 specific clothing style tips for this body type in Indian fashion context.

Return JSON:
{{
  "body_type": "type name",
  "description": "one sentence description",
  "tips": ["tip 1", "tip 2", "tip 3"],
  "avoid": ["what to avoid 1", "what to avoid 2"],
  "best_fits": ["best fit type 1", "best fit type 2"]
}}"""

    resp = await client.chat.completions.create(
        model=settings.groq_model,
        messages=[
            {"role": "system", "content": "You are an expert fashion stylist. Return only valid JSON."},
            {"role": "user",   "content": prompt},
        ],
        temperature=0.5,
        max_tokens=400,
        response_format={"type": "json_object"},
    )

    return json.loads(resp.choices[0].message.content)


async def generate_outfit_caption(
    outfit_items: list[dict],
    occasion: str,
) -> str:
    """Generate a shareable caption for a saved outfit."""
    await groq_limiter.acquire()
    client = _get_client()

    items_str = ", ".join(
        f"{item.get('name', 'item')} by {item.get('brand', 'brand')}"
        for item in outfit_items
    )

    prompt = f"""
Create a short, trendy Instagram-style caption (max 2 sentences) for this outfit:
Items: {items_str}
Occasion: {occasion}

Include relevant Indian fashion hashtags (max 5). Return only the caption text with hashtags."""

    resp = await client.chat.completions.create(
        model=settings.groq_model,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.9,
        max_tokens=150,
    )

    return resp.choices[0].message.content.strip()


# ── Helpers ───────────────────────────────────────────────────────────────────

def _build_catalog_summary(products: list[dict], gender: str) -> str:
    """
    Summarize product catalog for prompt.
    Send max 30 products (10 per category) to keep token count low.
    """
    by_category: dict[str, list] = {}
    for p in products:
        cat = p.get("category", "topwear")
        by_category.setdefault(cat, []).append(p)

    lines = []
    for cat, items in by_category.items():
        for item in items[:10]:
            lines.append(
                f'- ID:{item["id"]} | {item.get("name","")} | {item.get("brand","")} '
                f'| ₹{item.get("price","")} | {item.get("color","")} | {cat}'
            )

    return "\n".join(lines) if lines else "No products available"


def _build_prompt(
    occasion: str,
    catalog: str,
    measurements: Optional[dict],
    weather: Optional[dict],
    gender: str,
    skin_tone: Optional[str],
    preferences: Optional[dict],
) -> str:
    parts = [f"Create a complete outfit for occasion: **{occasion.upper()}**"]
    parts.append(f"Gender: {gender}")

    if measurements:
        parts.append(
            f"Body: {measurements.get('height_cm')}cm height, "
            f"{measurements.get('chest_cm')}cm chest, "
            f"{measurements.get('waist_cm')}cm waist"
        )

    if skin_tone:
        parts.append(f"Skin tone: {skin_tone}")

    if weather:
        parts.append(
            f"Weather: {weather.get('temp_c')}°C, {weather.get('condition')} "
            f"in {weather.get('city', 'India')}"
        )

    if preferences:
        if preferences.get("favorite_colors"):
            parts.append(f"Preferred colors: {', '.join(preferences['favorite_colors'])}")
        if preferences.get("brands"):
            parts.append(f"Preferred brands: {', '.join(preferences['brands'])}")

    parts.append(f"\nAvailable products:\n{catalog}")
    parts.append("\nReturn the best outfit combination using only IDs from the catalog above.")

    return "\n".join(parts)


def _fallback_suggestion(products: list[dict], gender: str) -> dict:
    """Return first available item per category as fallback."""
    result = {"top_id": None, "bottom_id": None, "shoes_id": None, "accessory_id": None,
              "occasion_tip": "Pick items that match your style.", "color_story": "Neutral palette",
              "confidence": 0.3}

    cat_map = {"topwear": "top_id", "bottomwear": "bottom_id",
               "footwear": "shoes_id", "accessory": "accessory_id"}

    for p in products:
        key = cat_map.get(p.get("category", ""))
        if key and result[key] is None:
            result[key] = p["id"]

    return result
