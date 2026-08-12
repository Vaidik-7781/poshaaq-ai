"""
Consent router.
Frontend gates photo upload behind POST /consent/accept.
Provides deletion endpoints for right-to-be-forgotten requests.
"""
import logging
from typing import Optional

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from services.consent_service import (
    full_user_data_deletion,
    get_user_consent_records,
    has_consented,
    record_consent,
    request_deletion,
)

logger = logging.getLogger(__name__)
router = APIRouter()


class AcceptConsentRequest(BaseModel):
    user_id: str
    photo_url: str
    consent_version: str = "v1"


class DeletePhotoRequest(BaseModel):
    user_id: str
    photo_url: Optional[str] = None   # None = delete all photos for this user


@router.post("/accept", summary="Record user consent for photo processing")
async def accept_consent(req: AcceptConsentRequest):
    """
    Must be called BEFORE a photo is sent to /avatar/create or /wardrobe/upload.
    Frontend should show a consent modal and only proceed after this succeeds.
    """
    try:
        record_id = record_consent(req.user_id, req.photo_url, req.consent_version)
        return {"success": True, "consent_id": record_id}
    except Exception as exc:
        logger.error(f"Consent recording failed: {exc}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/status", summary="Check if user has consented")
async def consent_status(user_id: str = Query(...)):
    """Returns whether the user has any active consent record on file."""
    return {"user_id": user_id, "has_consented": has_consented(user_id)}


@router.get("/records", summary="List user's consent records (data export)")
async def consent_records(user_id: str = Query(...)):
    """Part of GDPR data access right — show user what consent we have on file."""
    records = get_user_consent_records(user_id)
    return {"user_id": user_id, "records": records, "total": len(records)}


@router.post("/delete-photo", summary="Delete a specific consented photo")
async def delete_photo(req: DeletePhotoRequest):
    """
    Right-to-be-forgotten for a single photo (or all photos if photo_url omitted).
    Removes the storage object and marks the consent record deleted.
    """
    try:
        count = request_deletion(req.user_id, req.photo_url)
        return {"success": True, "deleted_count": count}
    except Exception as exc:
        logger.error(f"Photo deletion failed: {exc}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(exc))


@router.delete("/full-erasure", summary="Full account data erasure (GDPR)")
async def full_erasure(user_id: str = Query(...)):
    """
    Complete right-to-be-forgotten: deletes ALL user data —
    photos, avatar, wardrobe, try-on history, profile.
    This is irreversible. Frontend should require explicit confirmation.
    """
    try:
        summary = full_user_data_deletion(user_id)
        return {"success": True, "deleted": summary}
    except Exception as exc:
        logger.error(f"Full erasure failed: {exc}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(exc))
