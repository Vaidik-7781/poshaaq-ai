"""
Outfits router.
Save/fetch/delete outfits. Community public feed. Like + clone.
"""
import logging
import uuid
from typing import Optional

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from utils.supabase_client import get_client

logger = logging.getLogger(__name__)
router = APIRouter()


# ── Request / Response models ─────────────────────────────────────────────────

class OutfitItem(BaseModel):
    product_id: str
    garment_url: str
    category: str
    name: Optional[str] = None
    brand: Optional[str] = None
    price: Optional[float] = None


class SaveOutfitRequest(BaseModel):
    user_id: str
    name: Optional[str] = "My Outfit"
    items: list[OutfitItem]
    preview_image_url: Optional[str] = None
    occasion: Optional[str] = None
    total_price: Optional[float] = None
    is_public: bool = False


class OutfitResponse(BaseModel):
    id: str
    user_id: str
    name: Optional[str]
    items: list[dict]
    preview_image_url: Optional[str]
    occasion: Optional[str]
    total_price: Optional[float]
    is_public: bool
    likes: int
    created_at: str


class OutfitListResponse(BaseModel):
    outfits: list[OutfitResponse]
    total: int


# ── Endpoints ─────────────────────────────────────────────────────────────────

@router.post("/", summary="Save an outfit")
async def save_outfit(req: SaveOutfitRequest):
    """Save a complete outfit (selected items + try-on preview)."""
    client = get_client()

    outfit_id = uuid.uuid4().hex
    total     = req.total_price or sum(i.price or 0 for i in req.items)

    try:
        client.table("outfits").insert({
            "id":               outfit_id,
            "user_id":          req.user_id,
            "name":             req.name,
            "items":            [i.model_dump() for i in req.items],
            "preview_image_url": req.preview_image_url,
            "occasion":         req.occasion,
            "total_price":      round(total, 2),
            "is_public":        req.is_public,
            "likes":            0,
        }).execute()

        return {"success": True, "outfit_id": outfit_id}

    except Exception as exc:
        logger.error(f"Save outfit error: {exc}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/user/{user_id}", summary="Get all outfits for a user")
async def get_user_outfits(
    user_id: str,
    page:    int = Query(1, ge=1),
    limit:   int = Query(20, ge=1, le=50),
    occasion: Optional[str] = Query(None),
):
    """Fetch all saved outfits for a user."""
    client = get_client()
    offset = (page - 1) * limit

    try:
        query = client.table("outfits").select("*", count="exact").eq("user_id", user_id)
        if occasion:
            query = query.eq("occasion", occasion)
        result = query.order("created_at", desc=True).range(offset, offset + limit - 1).execute()

        return OutfitListResponse(
            outfits=result.data or [],
            total=result.count or 0,
        )

    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/community", summary="Public community outfit feed")
async def community_feed(
    page:    int = Query(1, ge=1),
    limit:   int = Query(20, ge=1, le=50),
    occasion: Optional[str] = Query(None),
    sort_by: str = Query("likes", description="likes | recent"),
):
    """
    Public feed of outfits users have made public.
    Sorted by likes (trending) or recency.
    """
    client = get_client()
    offset = (page - 1) * limit

    try:
        query = (
            client.table("outfits")
            .select("*", count="exact")
            .eq("is_public", True)
        )
        if occasion:
            query = query.eq("occasion", occasion)

        order_col = "likes" if sort_by == "likes" else "created_at"
        result = query.order(order_col, desc=True).range(offset, offset + limit - 1).execute()

        return OutfitListResponse(
            outfits=result.data or [],
            total=result.count or 0,
        )

    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/{outfit_id}", summary="Get single outfit")
async def get_outfit(outfit_id: str):
    """Fetch a single outfit by ID."""
    client = get_client()
    try:
        result = client.table("outfits").select("*").eq("id", outfit_id).single().execute()
        if not result.data:
            raise HTTPException(status_code=404, detail="Outfit not found")
        return result.data
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.delete("/{outfit_id}", summary="Delete an outfit")
async def delete_outfit(outfit_id: str, user_id: str = Query(...)):
    """Delete an outfit (only by owner)."""
    client = get_client()
    try:
        client.table("outfits").delete().eq("id", outfit_id).eq("user_id", user_id).execute()
        return {"success": True}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.post("/{outfit_id}/like", summary="Like/unlike an outfit")
async def like_outfit(outfit_id: str):
    """Increment like count for a public outfit."""
    client = get_client()
    try:
        result = client.table("outfits").select("likes").eq("id", outfit_id).single().execute()
        if not result.data:
            raise HTTPException(status_code=404, detail="Outfit not found")

        new_likes = (result.data.get("likes") or 0) + 1
        client.table("outfits").update({"likes": new_likes}).eq("id", outfit_id).execute()
        return {"success": True, "likes": new_likes}

    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.post("/{outfit_id}/make-public", summary="Toggle outfit public/private")
async def toggle_public(outfit_id: str, user_id: str = Query(...), is_public: bool = Query(...)):
    """Toggle whether an outfit appears in the community feed."""
    client = get_client()
    try:
        client.table("outfits").update({"is_public": is_public}).eq("id", outfit_id).eq("user_id", user_id).execute()
        return {"success": True, "is_public": is_public}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
