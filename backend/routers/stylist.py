"""
AI Stylist router.
Groq-powered outfit suggestions.
Weather-aware recommendations.
Body-type advice.
Outfit caption generation.
"""
import logging
from typing import Optional

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from services.ai_stylist import (
    generate_outfit_caption,
    get_body_type_advice,
    suggest_outfit,
)
from services.weather_service import get_current_weather
from utils.supabase_client import get_client

logger = logging.getLogger(__name__)
router = APIRouter()


# ── Request models ────────────────────────────────────────────────────────────

class SuggestOutfitRequest(BaseModel):
    user_id: Optional[str] = None
    occasion: str                          # college | date_night | wedding | gym | office | ethnic
    gender: str = "male"
    city: Optional[str] = None            # for weather-aware suggestions
    skin_tone: Optional[str] = None       # hex color
    measurements: Optional[dict] = None
    preferences: Optional[dict] = None    # {favorite_colors, brands}
    product_ids: Optional[list[str]] = None  # limit suggestions to these products


class BodyAdviceRequest(BaseModel):
    measurements: dict
    gender: str = "male"


class CaptionRequest(BaseModel):
    outfit_items: list[dict]              # [{name, brand, category}]
    occasion: str


# ── Endpoints ─────────────────────────────────────────────────────────────────

@router.post("/suggest", summary="Get AI outfit suggestion for an occasion")
async def suggest(req: SuggestOutfitRequest):
    """
    Get a complete outfit suggestion powered by Groq LLM.
    Returns product IDs from the catalog that form the best outfit
    for the given occasion, body type, and weather.
    """
    client = get_client()

    # fetch relevant products from Supabase
    try:
        query = client.table("products").select(
            "id,name,brand,category,sub_category,price,color,image_url,gender"
        )

        if req.gender and req.gender != "all":
            query = query.in_("gender", [req.gender, "unisex"])

        # for ethnic occasions, boost ethnic category
        if req.occasion in ("wedding", "festival", "ethnic", "puja"):
            query = query.in_("category", ["ethnic", "topwear", "footwear"])

        if req.product_ids:
            query = query.in_("id", req.product_ids)

        result = query.limit(60).execute()
        products = result.data or []

    except Exception as exc:
        logger.error(f"Product fetch failed: {exc}")
        products = []

    if not products:
        raise HTTPException(status_code=404, detail="No products available for suggestion")

    # get weather if city provided
    weather = None
    if req.city:
        weather = await get_current_weather(req.city)

    # call Groq stylist
    try:
        suggestion = await suggest_outfit(
            occasion=req.occasion,
            available_products=products,
            measurements=req.measurements,
            weather=weather,
            gender=req.gender,
            skin_tone=req.skin_tone,
            user_preferences=req.preferences,
        )
    except Exception as exc:
        logger.error(f"Stylist error: {exc}", exc_info=True)
        raise HTTPException(status_code=502, detail=f"AI Stylist unavailable: {exc}")

    # enrich with full product details
    suggested_ids = [
        v for k, v in suggestion.items()
        if k.endswith("_id") and v
    ]

    enriched_products = {}
    if suggested_ids:
        try:
            prod_result = (
                client.table("products")
                .select("*")
                .in_("id", suggested_ids)
                .execute()
            )
            for p in (prod_result.data or []):
                enriched_products[p["id"]] = p
        except Exception:
            pass

    return {
        "success":    True,
        "occasion":   req.occasion,
        "suggestion": suggestion,
        "products":   enriched_products,
        "weather":    weather,
    }


@router.post("/body-advice", summary="Get body-type styling advice")
async def body_advice(req: BodyAdviceRequest):
    """
    Analyze user body measurements and return:
    - Body type classification
    - 3 specific style tips
    - What to avoid
    - Best cut/fit recommendations
    """
    try:
        advice = await get_body_type_advice(req.measurements, req.gender)
        return {"success": True, "advice": advice}
    except Exception as exc:
        logger.error(f"Body advice error: {exc}", exc_info=True)
        raise HTTPException(status_code=502, detail=str(exc))


@router.post("/caption", summary="Generate shareable outfit caption")
async def caption(req: CaptionRequest):
    """Generate an Instagram-style caption with hashtags for an outfit."""
    try:
        text = await generate_outfit_caption(req.outfit_items, req.occasion)
        return {"success": True, "caption": text}
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))


@router.get("/weather", summary="Get weather for styling context")
async def weather(city: str = Query(..., description="City name e.g. Mumbai, Delhi")):
    """Fetch current weather + fabric recommendations for a city."""
    result = await get_current_weather(city)
    if not result:
        raise HTTPException(status_code=503, detail="Weather service unavailable or city not found")
    return {"success": True, "weather": result}


@router.get("/occasions", summary="List supported styling occasions")
async def occasions():
    return {
        "occasions": [
            {"id": "college",     "label": "College Look",  "type": "casual"},
            {"id": "date_night",  "label": "Date Night",    "type": "smart_casual"},
            {"id": "office",      "label": "Office",        "type": "formal"},
            {"id": "wedding",     "label": "Wedding",       "type": "ethnic_formal"},
            {"id": "gym",         "label": "Gym Ready",     "type": "athletic"},
            {"id": "festival",    "label": "Festival",      "type": "ethnic_casual"},
            {"id": "party",       "label": "Party",         "type": "smart_casual"},
            {"id": "travel",      "label": "Travel",        "type": "casual"},
            {"id": "beach",       "label": "Beach",         "type": "casual"},
            {"id": "formal",      "label": "Formal Event",  "type": "formal"},
        ]
    }


# ── Agentic Stylist (multi-step tool-calling) ────────────────────────────────

class AgenticSuggestRequest(BaseModel):
    occasion: str
    gender: str = "male"
    city: Optional[str] = None
    measurements: Optional[dict] = None
    user_request: Optional[str] = None   # freeform, e.g. "something under 2000 rupees"


@router.post("/suggest/agentic", summary="Agentic multi-step outfit recommendation")
async def suggest_agentic(req: AgenticSuggestRequest):
    """
    Real agentic recommendation — the model reasons across multiple turns:
    checks weather, searches the catalog for real products, verifies size
    fit, and only then commits to a final outfit with justification.

    Slower than /suggest (typically 3-8s vs <1s) since it makes several
    LLM calls with tool execution in between, but produces recommendations
    grounded in real catalog data and weather/fit checks rather than a
    single blind guess.

    Returns the full reasoning trace so the frontend can show *why* the
    agent picked what it picked (transparency, and useful for debugging
    when a recommendation seems off).
    """
    from services.agent_stylist import run_stylist_agent

    try:
        result = await run_stylist_agent(
            occasion=req.occasion,
            gender=req.gender,
            city=req.city,
            measurements=req.measurements,
            user_request=req.user_request,
        )
        return {"success": True, **result}
    except Exception as exc:
        logger.error(f"Agentic stylist failed: {exc}", exc_info=True)
        raise HTTPException(status_code=502, detail=f"Agentic stylist unavailable: {exc}")


# ── Outfit compatibility scoring ──────────────────────────────────────────────

class CompatibilityRequest(BaseModel):
    product_ids: list[str]


@router.post("/compatibility", summary="Score how well a set of items work together")
async def compatibility_score(req: CompatibilityRequest):
    """
    Heuristic outfit-coherence score based on semantic embedding similarity
    across the selected products. Not a trained fashion-compatibility model —
    honestly labeled as a heuristic in the response.
    """
    from services.embedding_service import outfit_compatibility_score

    if len(req.product_ids) < 2:
        raise HTTPException(status_code=400, detail="Need at least 2 products to score compatibility")

    result = await outfit_compatibility_score(req.product_ids)
    return {"success": True, **result}


# ── Semantic search ───────────────────────────────────────────────────────────

@router.get("/search/semantic", summary="Semantic (meaning-based) product search")
async def semantic_search_endpoint(
    q: str = Query(..., min_length=2, description="Natural language query, e.g. 'flowy summer dress'"),
    category: Optional[str] = Query(None),
    limit: int = Query(20, ge=1, le=50),
):
    """
    Unlike /products/search (exact keyword match), this understands meaning —
    "breezy linen shirt" will find relevant results even if products don't
    contain those exact words in their name.
    """
    from services.embedding_service import semantic_search

    results = await semantic_search(q, category=category, limit=limit)
    return {"success": True, "products": results, "total": len(results)}
