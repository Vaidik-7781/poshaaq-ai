"""
REAL integration tests — these hit an actual running backend instance.
Unlike test_tryon.py / test_products.py (which mock everything), these
tests prove the system actually works end-to-end against real services.

Requirements:
  - Backend must be running (locally or staging) at TEST_BACKEND_URL
  - .env must have real SUPABASE_URL, SUPABASE_SERVICE_KEY, HF_TOKEN set
  - At least one product must be seeded in the products table

Run with:
  TEST_BACKEND_URL=http://localhost:8000 pytest tests/test_integration_real.py -v -m integration

These are marked with @pytest.mark.integration and SKIPPED by default in CI
(they cost real HuggingFace quota and need real infra) — run manually before
each deploy to confirm the system actually works, not just that mocks pass.
"""
import os

import httpx
import pytest

BACKEND_URL = os.getenv("TEST_BACKEND_URL", "http://localhost:8000")

# A real, small, public test image — adjust to a real photo of a person
# standing in a neutral pose for actual quality validation.
SAMPLE_PERSON_PHOTO = "https://images.unsplash.com/photo-1633332755192-727a05c4013d?w=768"
SAMPLE_GARMENT_IMAGE = "https://images.unsplash.com/photo-1620799140408-edc6dcb6d633?w=768"

pytestmark = pytest.mark.integration


@pytest.fixture(scope="module")
def client():
    with httpx.Client(base_url=BACKEND_URL, timeout=120.0) as c:
        yield c


def test_health_endpoint_reachable(client):
    """Most basic smoke test — is the backend even up?"""
    resp = client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["service"] == "poshaaq-backend"


def test_health_dependencies_configured(client):
    """Verify Supabase and HuggingFace are actually configured, not just code that compiles."""
    resp = client.get("/health")
    data = resp.json()
    deps = data["dependencies"]

    assert deps.get("supabase") == "ok", f"Supabase not connected: {deps.get('supabase')}"
    assert deps.get("huggingface") == "token_set", "HF_TOKEN not set — try-on will fail"


def test_products_endpoint_has_real_data(client):
    """Catalog must actually have seeded products, not return an empty/broken list."""
    resp = client.get("/products/", params={"limit": 5})
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] > 0, (
        "Products table is empty — run scripts/seed_products.py before "
        "considering the catalog functional"
    )
    assert len(data["products"]) > 0
    # spot-check shape of first product
    p = data["products"][0]
    assert p.get("image_url"), "Seeded product missing image_url"
    assert p.get("name")


@pytest.mark.slow
def test_real_single_tryon_completes(client):
    """
    THE critical test: does a real try-on call actually produce a usable
    result image, end to end, against the real IDM-VTON HuggingFace Space?

    This is the single most important test in the entire suite — if this
    fails, the core product premise doesn't work yet, regardless of how
    much UI is built around it.
    """
    resp = client.post("/tryon/single", json={
        "person_image_url": SAMPLE_PERSON_PHOTO,
        "garment_image_url": SAMPLE_GARMENT_IMAGE,
        "category": "topwear",
        "pose": "front",
    })

    assert resp.status_code == 200, f"Try-on request failed: {resp.text}"
    data = resp.json()
    assert data["success"] is True
    assert data["result_image_url"], "No result image URL returned"
    assert data["result_image_url"].startswith("http"), "Result URL malformed"

    # confirm the result image actually exists and is fetchable
    img_resp = httpx.get(data["result_image_url"], timeout=30)
    assert img_resp.status_code == 200, "Result image URL returns broken/missing image"
    assert len(img_resp.content) > 1000, "Result image suspiciously small — likely broken"


@pytest.mark.slow
def test_size_recommendation_real_brand(client):
    """Size calculator with a real brand from size_charts.json."""
    resp = client.post("/avatar/size-recommendation", json={
        "measurements": {
            "height_cm": 178, "weight_kg": 75,
            "chest_cm": 96, "waist_cm": 80, "hip_cm": 98,
        },
        "brand": "levi's",
        "category": "bottomwear",
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["recommended_size"] in ["28", "30", "32", "34", "36", "38"]
    assert 0 <= data["fit_score"] <= 100


def test_ethnic_garment_types_listed(client):
    resp = client.get("/ethnic/garment-types")
    assert resp.status_code == 200
    types = resp.json()["types"]
    assert len(types) >= 6


def test_consent_flow_record_and_check(client):
    """Real flow: record consent, then verify status check reflects it."""
    test_user = "test_integration_user_001"
    test_photo = "https://images.unsplash.com/photo-1633332755192-727a05c4013d?w=200"

    accept_resp = client.post("/consent/accept", json={
        "user_id": test_user,
        "photo_url": test_photo,
    })
    assert accept_resp.status_code == 200

    status_resp = client.get("/consent/status", params={"user_id": test_user})
    assert status_resp.status_code == 200
    assert status_resp.json()["has_consented"] is True

    # cleanup — delete the test consent record
    client.post("/consent/delete-photo", json={"user_id": test_user, "photo_url": test_photo})


def test_ssrf_protection_blocks_internal_url(client):
    """Confirm URL validator actually rejects internal/private addresses."""
    resp = client.post("/tryon/single", json={
        "person_image_url": "http://169.254.169.254/latest/meta-data/",
        "garment_image_url": SAMPLE_GARMENT_IMAGE,
        "category": "topwear",
    })
    # should be rejected before any processing happens
    assert resp.status_code in (400, 422), (
        "SSRF protection did not block a request targeting cloud metadata endpoint"
    )
