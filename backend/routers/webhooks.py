"""
Clerk Webhooks router.
Receives user.created / user.updated / user.deleted events from Clerk
and syncs them to our own user_profiles table + handles full data
erasure when a Clerk account is deleted.

Setup in Clerk Dashboard:
  Webhooks → Add Endpoint → https://your-backend/webhooks/clerk
  Subscribe to: user.created, user.updated, user.deleted
  Copy the signing secret into CLERK_WEBHOOK_SECRET env var
"""
import logging
import os

from fastapi import APIRouter, HTTPException, Request

logger = logging.getLogger(__name__)
router = APIRouter()

CLERK_WEBHOOK_SECRET = os.getenv("CLERK_WEBHOOK_SECRET", "")


def _verify_signature(payload: bytes, headers: dict) -> bool:
    """
    Verify Clerk's Svix webhook signature.
    Clerk uses Svix under the hood — svix-id, svix-timestamp, svix-signature headers.
    """
    if not CLERK_WEBHOOK_SECRET:
        logger.warning("CLERK_WEBHOOK_SECRET not set — skipping signature verification (DEV ONLY)")
        return True

    try:
        from svix.webhooks import Webhook
        wh = Webhook(CLERK_WEBHOOK_SECRET)
        wh.verify(payload, headers)
        return True
    except ImportError:
        logger.warning("svix package not installed — skipping signature verification. pip install svix")
        return True
    except Exception as exc:
        logger.error(f"Webhook signature verification failed: {exc}")
        return False


@router.post("/clerk", summary="Clerk user lifecycle webhook")
async def clerk_webhook(request: Request):
    """
    Handles:
      - user.created → create user_profiles row
      - user.updated → sync name/email changes
      - user.deleted → trigger full data erasure
    """
    body = await request.body()
    headers = {
        "svix-id":        request.headers.get("svix-id", ""),
        "svix-timestamp": request.headers.get("svix-timestamp", ""),
        "svix-signature": request.headers.get("svix-signature", ""),
    }

    if not _verify_signature(body, headers):
        raise HTTPException(status_code=401, detail="Invalid webhook signature")

    import json
    payload = json.loads(body)
    event_type = payload.get("type")
    data       = payload.get("data", {})

    logger.info(f"Clerk webhook received: {event_type}")

    if event_type == "user.created":
        await _handle_user_created(data)
    elif event_type == "user.updated":
        await _handle_user_updated(data)
    elif event_type == "user.deleted":
        await _handle_user_deleted(data)
    else:
        logger.info(f"Unhandled Clerk event type: {event_type}")

    return {"received": True}


async def _handle_user_created(data: dict) -> None:
    from utils.supabase_client import get_client

    user_id = data.get("id")
    emails  = data.get("email_addresses", [])
    email   = emails[0]["email_address"] if emails else None
    name    = f"{data.get('first_name','')} {data.get('last_name','')}".strip() or None

    if not user_id:
        return

    client = get_client()
    try:
        client.table("user_profiles").upsert({
            "user_id": user_id,
            "email":   email,
            "name":    name,
        }).execute()
        logger.info(f"Synced new user {user_id} from Clerk webhook")
    except Exception as exc:
        logger.error(f"Failed to sync new user: {exc}")


async def _handle_user_updated(data: dict) -> None:
    from utils.supabase_client import get_client

    user_id = data.get("id")
    emails  = data.get("email_addresses", [])
    email   = emails[0]["email_address"] if emails else None
    name    = f"{data.get('first_name','')} {data.get('last_name','')}".strip() or None

    if not user_id:
        return

    client = get_client()
    try:
        update_data = {k: v for k, v in {"email": email, "name": name}.items() if v}
        if update_data:
            client.table("user_profiles").update(update_data).eq("user_id", user_id).execute()
            logger.info(f"Synced user update {user_id} from Clerk webhook")
    except Exception as exc:
        logger.error(f"Failed to sync user update: {exc}")


async def _handle_user_deleted(data: dict) -> None:
    """When a user deletes their Clerk account, erase all our data for them too."""
    from services.consent_service import full_user_data_deletion

    user_id = data.get("id")
    if not user_id:
        return

    try:
        summary = full_user_data_deletion(user_id)
        logger.info(f"Erased all data for deleted Clerk user {user_id}: {summary}")
    except Exception as exc:
        logger.error(f"Failed to erase data for deleted user {user_id}: {exc}")
