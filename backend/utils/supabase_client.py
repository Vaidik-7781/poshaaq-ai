import logging
import os
import uuid
from typing import Optional

from supabase import create_client, Client

logger = logging.getLogger(__name__)

_client: Optional[Client] = None


def init_supabase() -> None:
    global _client
    from config import settings
    url = settings.supabase_url
    key = settings.supabase_service_key
    if not url or not key:
        raise EnvironmentError("SUPABASE_URL and SUPABASE_SERVICE_KEY must be set")
    _client = create_client(url, key)
    logger.info("Supabase client initialised")


def get_client() -> Client:
    if _client is None:
        init_supabase()
    return _client


# ── Storage ───────────────────────────────────────────────────────────────────

def upload_image(
    data: bytes,
    folder: str,
    filename: Optional[str] = None,
    content_type: str = "image/png",
) -> str:
    """
    Upload image bytes to Supabase Storage bucket 'poshaaq-assets'.
    Returns public URL.
    """
    client = get_client()
    if filename is None:
        filename = f"{uuid.uuid4().hex}.png"

    path = f"{folder}/{filename}"

    client.storage.from_("poshaaq-assets").upload(
        path=path,
        file=data,
        file_options={"content-type": content_type, "upsert": "true"},
    )

    public_url = client.storage.from_("poshaaq-assets").get_public_url(path)
    logger.debug(f"Uploaded image to {path} → {public_url}")
    return public_url


def upload_mesh(data: bytes, filename: Optional[str] = None) -> str:
    """Upload .obj mesh file to Supabase Storage."""
    client = get_client()
    if filename is None:
        filename = f"{uuid.uuid4().hex}.obj"
    path = f"meshes/{filename}"
    client.storage.from_("poshaaq-assets").upload(
        path=path,
        file=data,
        file_options={"content-type": "model/obj", "upsert": "true"},
    )
    return client.storage.from_("poshaaq-assets").get_public_url(path)


# ── Try-On Cache ─────────────────────────────────────────────────────────────

def get_cached_tryon(cache_key: str) -> Optional[str]:
    """Return cached result image URL or None."""
    try:
        client = get_client()
        resp = (
            client.table("tryon_cache")
            .select("result_url")
            .eq("cache_key", cache_key)
            .single()
            .execute()
        )
        if resp.data:
            logger.debug(f"Cache HIT for key {cache_key[:8]}...")
            return resp.data["result_url"]
    except Exception as e:
        logger.warning(f"Cache lookup failed: {e}")
    return None


def save_tryon_cache(cache_key: str, result_url: str) -> None:
    """Persist try-on result to cache table."""
    try:
        client = get_client()
        client.table("tryon_cache").upsert(
            {"cache_key": cache_key, "result_url": result_url}
        ).execute()
        logger.debug(f"Cached tryon result for key {cache_key[:8]}...")
    except Exception as e:
        logger.warning(f"Cache save failed: {e}")


# ── Sessions ─────────────────────────────────────────────────────────────────

def save_tryon_session(
    user_id: Optional[str],
    outfit_items: list,
    result_url: str,
    pose: str,
) -> str:
    """Insert a try-on session row, return session_id."""
    client = get_client()
    session_id = uuid.uuid4().hex
    client.table("tryon_sessions").insert(
        {
            "id": session_id,
            "user_id": user_id,
            "outfit_items": outfit_items,
            "result_image_url": result_url,
            "pose": pose,
        }
    ).execute()
    return session_id


def save_avatar(
    user_id: str,
    mesh_url: str,
    preview_url: str,
    measurements: dict,
    skin_tone: str,
) -> str:
    """Upsert avatar row for user, return avatar_id."""
    client = get_client()
    avatar_id = uuid.uuid4().hex
    client.table("avatars").upsert(
        {
            "id": avatar_id,
            "user_id": user_id,
            "mesh_url": mesh_url,
            "preview_image_url": preview_url,
            "measurements": measurements,
            "skin_tone": skin_tone,
        }
    ).execute()
    return avatar_id


# ── Products ──────────────────────────────────────────────────────────────────

def get_product(product_id: str) -> Optional[dict]:
    try:
        client = get_client()
        resp = (
            client.table("products")
            .select("*")
            .eq("id", product_id)
            .single()
            .execute()
        )
        return resp.data
    except Exception:
        return None
