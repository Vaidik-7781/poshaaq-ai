"""
URL Validator — SSRF protection.

Any endpoint that accepts a URL and fetches it server-side (try-on,
avatar creation, wardrobe imports) is a potential SSRF vector: a malicious
user could pass an internal URL (http://localhost:8000/admin,
http://169.254.169.254/latest/meta-data/ for cloud metadata, etc.) and
trick the backend into fetching/leaking internal resources.

This module validates that any user-supplied image URL:
  1. Uses http/https only
  2. Does not resolve to a private/internal/loopback IP
  3. Is not pointing at cloud metadata endpoints
  4. Optionally, is restricted to an allowlist of trusted domains
"""
import ipaddress
import logging
import socket
from urllib.parse import urlparse

from fastapi import HTTPException

logger = logging.getLogger(__name__)

# Domains we know are safe (our own storage, common CDNs).
# Extend this as needed. If ALLOWLIST_ENFORCED is True, ONLY these are permitted.
TRUSTED_DOMAIN_SUFFIXES = [
    ".supabase.co",
    ".supabase.in",
    "lh3.googleusercontent.com",
    "drive.google.com",
    "images.unsplash.com",
    "huggingface.co",
    "hf.space",
]

# Set True for maximum safety (only allow known-good domains).
# Set False to allow any public URL except blocked private ranges
# (more flexible, still SSRF-safe, but accepts arbitrary third-party hosts).
ALLOWLIST_ENFORCED = False

# Cloud metadata endpoints — always blocked regardless of allowlist mode
BLOCKED_HOSTS = {
    "169.254.169.254",   # AWS/GCP/Azure metadata
    "metadata.google.internal",
    "metadata.azure.com",
}


def validate_image_url(url: str) -> None:
    """
    Validate a user-supplied image URL before the backend fetches it.
    Raises HTTPException(400) if the URL is unsafe.
    Call this at the top of any router handler that accepts an image_url
    field that will be passed to download_image().
    """
    if not url or not isinstance(url, str):
        raise HTTPException(status_code=400, detail="Missing or invalid image URL")

    parsed = urlparse(url)

    # 1. scheme check
    if parsed.scheme not in ("http", "https"):
        raise HTTPException(status_code=400, detail="Image URL must use http or https")

    hostname = parsed.hostname
    if not hostname:
        raise HTTPException(status_code=400, detail="Image URL has no valid hostname")

    # 2. explicit blocked hosts (cloud metadata etc.)
    if hostname.lower() in BLOCKED_HOSTS:
        logger.warning(f"Blocked SSRF attempt targeting metadata host: {hostname}")
        raise HTTPException(status_code=400, detail="This URL is not allowed")

    # 3. allowlist check (if enforced)
    if ALLOWLIST_ENFORCED:
        if not any(hostname.endswith(suffix) for suffix in TRUSTED_DOMAIN_SUFFIXES):
            raise HTTPException(
                status_code=400,
                detail="Image URL must be from a trusted source. "
                       "Please upload directly instead of linking external URLs.",
            )

    # 4. resolve hostname and check for private/loopback/link-local IPs
    #    (protects against DNS rebinding to internal addresses even for
    #    "trusted-looking" hostnames, and catches raw IP URLs)
    try:
        resolved_ips = socket.getaddrinfo(hostname, None)
    except socket.gaierror:
        raise HTTPException(status_code=400, detail="Could not resolve image URL hostname")

    for family, _, _, _, sockaddr in resolved_ips:
        ip_str = sockaddr[0]
        try:
            ip = ipaddress.ip_address(ip_str)
        except ValueError:
            continue

        if (
            ip.is_private
            or ip.is_loopback
            or ip.is_link_local
            or ip.is_multicast
            or ip.is_reserved
            or ip.is_unspecified
        ):
            logger.warning(f"Blocked SSRF attempt: {hostname} resolves to private IP {ip_str}")
            raise HTTPException(
                status_code=400,
                detail="This URL points to a restricted network address and cannot be processed",
            )


def is_safe_url(url: str) -> bool:
    """Non-raising variant — returns True/False instead of throwing."""
    try:
        validate_image_url(url)
        return True
    except HTTPException:
        return False
