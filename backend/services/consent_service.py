"""
Consent Service.
Records user consent for photo processing. Manages retention and deletion.

Legal basis: before processing any biometric/body photo, we must record
explicit consent. This service is the source of truth for:
  - Whether a user has consented (and when)
  - Which photo URLs belong to which consent record
  - Deletion requests (right to be forgotten)
"""
import logging
import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional

from utils.supabase_client import get_client

logger = logging.getLogger(__name__)

DEFAULT_RETENTION_DAYS = 90   # auto-delete unconsented/unsaved photos after this


def record_consent(
    user_id: str,
    photo_url: str,
    consent_version: str = "v1",
) -> str:
    """
    Record that a user consented to processing a specific photo.
    Returns the consent_log record id.
    """
    client = get_client()
    record_id = uuid.uuid4().hex

    client.table("consent_log").insert({
        "id":              record_id,
        "user_id":         user_id,
        "photo_url":       photo_url,
        "consent_version": consent_version,
        "consented_at":    datetime.now(timezone.utc).isoformat(),
        "deleted_at":       None,
    }).execute()

    logger.info(f"Consent recorded [{record_id[:8]}] user={user_id}")
    return record_id


def has_consented(user_id: str) -> bool:
    """Check if user has any active (non-deleted) consent record."""
    client = get_client()
    try:
        resp = (
            client.table("consent_log")
            .select("id")
            .eq("user_id", user_id)
            .is_("deleted_at", "null")
            .limit(1)
            .execute()
        )
        return bool(resp.data)
    except Exception as exc:
        logger.error(f"Consent check failed: {exc}")
        return False


def get_user_consent_records(user_id: str) -> list[dict]:
    """Return all consent records for a user (for their data export / review)."""
    client = get_client()
    try:
        resp = (
            client.table("consent_log")
            .select("*")
            .eq("user_id", user_id)
            .order("consented_at", desc=True)
            .execute()
        )
        return resp.data or []
    except Exception:
        return []


def request_deletion(user_id: str, photo_url: Optional[str] = None) -> int:
    """
    Mark consent record(s) as deleted and remove underlying storage objects.
    If photo_url is None, deletes ALL of the user's photo consent records
    (full right-to-be-forgotten request).

    Returns count of records deleted.
    """
    client = get_client()

    query = client.table("consent_log").select("*").eq("user_id", user_id).is_("deleted_at", "null")
    if photo_url:
        query = query.eq("photo_url", photo_url)

    try:
        records = query.execute().data or []
    except Exception as exc:
        logger.error(f"Deletion lookup failed: {exc}")
        return 0

    deleted_count = 0
    now_iso = datetime.now(timezone.utc).isoformat()

    for record in records:
        try:
            # mark consent record deleted
            client.table("consent_log").update({"deleted_at": now_iso}).eq("id", record["id"]).execute()

            # attempt to remove the actual storage object
            _delete_storage_object(record["photo_url"])
            deleted_count += 1
        except Exception as exc:
            logger.error(f"Failed to delete consent record {record['id']}: {exc}")

    logger.info(f"Deleted {deleted_count} consent record(s) for user={user_id}")
    return deleted_count


def _delete_storage_object(url: str) -> None:
    """Best-effort delete of a Supabase Storage object given its public URL."""
    try:
        client = get_client()
        # extract path after the bucket name in the public URL
        marker = "/poshaaq-assets/"
        if marker in url:
            path = url.split(marker, 1)[1]
            client.storage.from_("poshaaq-assets").remove([path])
    except Exception as exc:
        logger.warning(f"Storage object deletion failed for {url[:60]}: {exc}")


def full_user_data_deletion(user_id: str) -> dict:
    """
    GDPR-style full erasure: delete consent records, photos, avatar,
    try-on sessions, wardrobe items for this user.
    Returns a summary of what was deleted.
    """
    client = get_client()
    summary = {}

    # delete consent + underlying photos
    summary["consent_records"] = request_deletion(user_id)

    # delete other user data tables
    for table in ["avatars", "tryon_sessions", "wardrobe_items", "user_profiles"]:
        try:
            result = client.table(table).delete().eq("user_id", user_id).execute()
            summary[table] = len(result.data or [])
        except Exception as exc:
            logger.error(f"Failed to delete from {table}: {exc}")
            summary[table] = 0

    logger.info(f"Full data deletion complete for user={user_id}: {summary}")
    return summary


def cleanup_expired_photos(retention_days: int = DEFAULT_RETENTION_DAYS) -> int:
    """
    Scheduled job: delete photos older than retention_days that were
    never "kept" (i.e. never saved as part of an active avatar).
    Run this daily via a cron job / scheduled task.
    """
    client = get_client()
    cutoff = (datetime.now(timezone.utc) - timedelta(days=retention_days)).isoformat()

    try:
        expired = (
            client.table("consent_log")
            .select("*")
            .lt("consented_at", cutoff)
            .is_("deleted_at", "null")
            .execute()
            .data or []
        )
    except Exception as exc:
        logger.error(f"Expired photo lookup failed: {exc}")
        return 0

    count = 0
    for record in expired:
        # skip if this photo is the user's active avatar source
        if _is_active_avatar_photo(record["user_id"], record["photo_url"]):
            continue
        request_deletion(record["user_id"], record["photo_url"])
        count += 1

    logger.info(f"Retention cleanup: deleted {count} expired photo(s)")
    return count


def _is_active_avatar_photo(user_id: str, photo_url: str) -> bool:
    client = get_client()
    try:
        resp = (
            client.table("avatars")
            .select("id")
            .eq("user_id", user_id)
            .eq("source_photo_url", photo_url)
            .limit(1)
            .execute()
        )
        return bool(resp.data)
    except Exception:
        return False
