"""
Clerk JWT verification middleware.
Validates Bearer tokens issued by Clerk on the frontend.
Attaches user_id to request state.

Usage:
    from middleware.auth import get_current_user

    @router.get("/protected")
    async def protected(user_id: str = Depends(get_current_user)):
        ...
"""
import logging
import os
from typing import Optional

import httpx
from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from config import settings

logger     = logging.getLogger(__name__)
bearer     = HTTPBearer(auto_error=False)

# Clerk JWKS endpoint — fetched once and cached
_JWKS_URL  = None
_JWKS_CACHE: Optional[dict] = None


def _get_jwks_url() -> str:
    global _JWKS_URL
    if _JWKS_URL:
        return _JWKS_URL
    # derive from publishable key: pk_live_xxx → https://xxx.clerk.accounts.dev/.well-known/jwks.json
    pk = settings.clerk_publishable_key
    if pk and pk.startswith("pk_"):
        parts = pk.split("_")
        if len(parts) >= 3:
            domain = parts[2]
            import base64
            try:
                decoded = base64.b64decode(domain + "==").decode()
                _JWKS_URL = f"https://{decoded}/.well-known/jwks.json"
                return _JWKS_URL
            except Exception:
                pass
    # fallback: use frontend URL
    _JWKS_URL = f"{settings.frontend_url}/.well-known/jwks.json"
    return _JWKS_URL


async def _fetch_jwks() -> dict:
    global _JWKS_CACHE
    if _JWKS_CACHE:
        return _JWKS_CACHE
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(_get_jwks_url())
            resp.raise_for_status()
            _JWKS_CACHE = resp.json()
            return _JWKS_CACHE
    except Exception as exc:
        logger.warning(f"JWKS fetch failed: {exc}")
        return {}


def _verify_jwt(token: str) -> Optional[str]:
    """
    Verify Clerk JWT and return user_id (sub claim).
    Returns None if invalid.
    """
    try:
        import jwt
        from jwt import PyJWKClient

        jwks_url = _get_jwks_url()
        jwks_client = PyJWKClient(jwks_url)
        signing_key = jwks_client.get_signing_key_from_jwt(token)

        payload = jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            options={"verify_aud": False},
        )
        return payload.get("sub")

    except Exception as exc:
        logger.debug(f"JWT verification failed: {exc}")
        return None


# ── FastAPI dependencies ──────────────────────────────────────────────────────

async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer),
) -> str:
    """
    Dependency: require valid Clerk JWT.
    Raises 401 if missing or invalid.
    """
    if not credentials:
        raise HTTPException(status_code=401, detail="Authentication required")

    user_id = _verify_jwt(credentials.credentials)
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    return user_id


async def get_optional_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer),
) -> Optional[str]:
    """
    Dependency: return user_id if authenticated, else None.
    Use for endpoints that work both logged-in and anonymous.
    """
    if not credentials:
        return None
    return _verify_jwt(credentials.credentials)
