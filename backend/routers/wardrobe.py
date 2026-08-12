"""
Wardrobe router.
Users upload their own clothes → stored in Supabase.
Mix owned items with catalog products in try-on.
"""
import logging
import uuid
from typing import Optional

from fastapi import APIRouter, File, Form, HTTPException, Query, UploadFile
from pydantic import BaseModel

from services.rembg_service import remove_background_from_bytes
from utils.supabase_client import get_client, upload_image

logger = logging.getLogger(__name__)
router = APIRouter()


class WardrobeItem(BaseModel):
    id: str
    user_id: str
    image_url: str
    clean_image_url: Optional[str] = None
    category: Optional[str] = None
    color: Optional[str] = None
    brand: Optional[str] = None
    notes: Optional[str] = None
    created_at: str


class AddWardrobeItemRequest(BaseModel):
    user_id: str
    image_url: str          # already uploaded somewhere
    category: Optional[str] = None
    color: Optional[str]    = None
    brand: Optional[str]    = None
    notes: Optional[str]    = None


# ── Endpoints ─────────────────────────────────────────────────────────────────

@router.post("/upload", summary="Upload a wardrobe item image")
async def upload_wardrobe_image(
    file:     UploadFile = File(...),
    user_id:  str        = Form(...),
    category: str        = Form(default="topwear"),
    color:    str        = Form(default=""),
    brand:    str        = Form(default=""),
    notes:    str        = Form(default=""),
    remove_bg: bool      = Form(default=True),
):
    """
    Upload a clothing image from user's own wardrobe.
    Optionally removes background for cleaner try-on input.
    Stores in Supabase Storage.
    """
    # validate file type
    if file.content_type not in ("image/jpeg", "image/png", "image/webp"):
        raise HTTPException(status_code=400, detail="Only JPEG, PNG, WEBP allowed")

    if file.size and file.size > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large (max 10MB)")

    img_bytes = await file.read()
    item_id   = uuid.uuid4().hex

    # upload original
    original_url = upload_image(
        img_bytes,
        folder=f"wardrobe/{user_id}",
        filename=f"{item_id}_original.jpg",
        content_type="image/jpeg",
    )

    # background removal
    clean_url = None
    if remove_bg:
        try:
            clean_bytes = await remove_background_from_bytes(img_bytes)
            clean_url   = upload_image(
                clean_bytes,
                folder=f"wardrobe/{user_id}",
                filename=f"{item_id}_clean.png",
                content_type="image/png",
            )
        except Exception as exc:
            logger.warning(f"BG removal failed for wardrobe item: {exc}")

    # save to DB
    client = get_client()
    client.table("wardrobe_items").insert({
        "id":              item_id,
        "user_id":         user_id,
        "image_url":       original_url,
        "clean_image_url": clean_url or original_url,
        "category":        category,
        "color":           color or None,
        "brand":           brand or None,
        "notes":           notes or None,
    }).execute()

    return {
        "success":         True,
        "item_id":         item_id,
        "image_url":       original_url,
        "clean_image_url": clean_url or original_url,
    }


@router.post("/add", summary="Add wardrobe item from URL")
async def add_wardrobe_item(req: AddWardrobeItemRequest):
    """Add a wardrobe item from an existing image URL (e.g. from catalog)."""
    client  = get_client()
    item_id = uuid.uuid4().hex

    try:
        client.table("wardrobe_items").insert({
            "id":       item_id,
            "user_id":  req.user_id,
            "image_url": req.image_url,
            "clean_image_url": req.image_url,
            "category": req.category,
            "color":    req.color,
            "brand":    req.brand,
            "notes":    req.notes,
        }).execute()
        return {"success": True, "item_id": item_id}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/{user_id}", summary="Get user's wardrobe items")
async def get_wardrobe(
    user_id:  str,
    category: Optional[str] = Query(None),
    page:     int = Query(1, ge=1),
    limit:    int = Query(20, ge=1, le=100),
):
    """Fetch all wardrobe items for a user."""
    client = get_client()
    offset = (page - 1) * limit

    try:
        query = (
            client.table("wardrobe_items")
            .select("*", count="exact")
            .eq("user_id", user_id)
        )
        if category:
            query = query.eq("category", category)

        result = query.order("created_at", desc=True).range(offset, offset + limit - 1).execute()
        return {
            "items": result.data or [],
            "total": result.count or 0,
            "page":  page,
        }

    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.delete("/{user_id}/{item_id}", summary="Remove a wardrobe item")
async def delete_wardrobe_item(user_id: str, item_id: str):
    """Remove an item from the user's wardrobe."""
    client = get_client()
    try:
        client.table("wardrobe_items").delete().eq("id", item_id).eq("user_id", user_id).execute()
        return {"success": True}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
