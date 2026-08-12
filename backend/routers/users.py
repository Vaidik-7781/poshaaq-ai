"""
Users router.
Profile management, body measurements, size history per brand.
"""
import logging
from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from utils.supabase_client import get_client

logger = logging.getLogger(__name__)
router = APIRouter()


# ── Request models ────────────────────────────────────────────────────────────

class UpsertProfileRequest(BaseModel):
    user_id: str
    name: Optional[str] = None
    email: Optional[str] = None
    gender: Optional[str] = None
    height_cm: Optional[float] = None
    weight_kg: Optional[float] = None
    chest_cm: Optional[float] = None
    waist_cm: Optional[float] = None
    hip_cm: Optional[float] = None
    shoulder_cm: Optional[float] = None
    inseam_cm: Optional[float] = None
    skin_tone: Optional[str] = None
    preferred_brands: Optional[list[str]] = None
    preferred_colors: Optional[list[str]] = None
    city: Optional[str] = None


class SizeFeedbackRequest(BaseModel):
    user_id: str
    brand: str
    category: str
    size_worn: str
    fit_feedback: str        # perfect | too_small | too_large


# ── Endpoints ─────────────────────────────────────────────────────────────────

@router.get("/{user_id}", summary="Get user profile")
async def get_profile(user_id: str):
    """Fetch full user profile including measurements and avatar."""
    client = get_client()
    try:
        profile = client.table("user_profiles").select("*").eq("user_id", user_id).single().execute()
        avatar  = client.table("avatars").select("*").eq("user_id", user_id).maybe_single().execute()

        return {
            "success": True,
            "profile": profile.data,
            "avatar":  avatar.data if avatar else None,
        }
    except Exception as exc:
        logger.error(f"Get profile error: {exc}", exc_info=True)
        raise HTTPException(status_code=404, detail="User not found")


@router.post("/", summary="Create or update user profile")
async def upsert_profile(req: UpsertProfileRequest):
    """Upsert user profile with measurements and preferences."""
    client = get_client()
    data = {k: v for k, v in req.model_dump().items() if v is not None}

    try:
        client.table("user_profiles").upsert(data).execute()
        return {"success": True, "user_id": req.user_id}
    except Exception as exc:
        logger.error(f"Upsert profile error: {exc}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/{user_id}/measurements", summary="Get body measurements")
async def get_measurements(user_id: str):
    """Return body measurements for avatar/size calculations."""
    client = get_client()
    try:
        result = (
            client.table("user_profiles")
            .select("height_cm,weight_kg,chest_cm,waist_cm,hip_cm,shoulder_cm,inseam_cm,skin_tone")
            .eq("user_id", user_id)
            .single()
            .execute()
        )
        return {"success": True, "measurements": result.data}
    except Exception:
        raise HTTPException(status_code=404, detail="Measurements not found")


@router.post("/size-feedback", summary="Record size feedback after purchase")
async def record_size_feedback(req: SizeFeedbackRequest):
    """
    Record what size user actually wore and if it fit.
    Used to improve future size recommendations per brand.
    """
    client = get_client()
    try:
        client.table("size_history").insert({
            "user_id":      req.user_id,
            "brand":        req.brand,
            "category":     req.category,
            "size_worn":    req.size_worn,
            "fit_feedback": req.fit_feedback,
        }).execute()
        return {"success": True}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/{user_id}/size-history", summary="Get brand size history")
async def get_size_history(user_id: str):
    """
    Return all brand-specific sizes this user has worn.
    Helps predict better fits for future purchases.
    """
    client = get_client()
    try:
        result = (
            client.table("size_history")
            .select("*")
            .eq("user_id", user_id)
            .order("created_at", desc=True)
            .execute()
        )
        # group by brand for easy frontend rendering
        by_brand: dict = {}
        for row in (result.data or []):
            brand = row["brand"]
            by_brand.setdefault(brand, []).append(row)

        return {"success": True, "size_history": by_brand}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.delete("/{user_id}", summary="Delete user account and all data")
async def delete_user(user_id: str):
    """Hard delete all user data (GDPR compliance)."""
    client = get_client()
    try:
        for table in ["user_profiles", "avatars", "tryon_sessions", "outfits",
                      "wardrobe_items", "size_history"]:
            client.table(table).delete().eq("user_id", user_id).execute()
        return {"success": True, "message": "All user data deleted"}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
