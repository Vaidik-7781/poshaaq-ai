"""Tests for /tryon endpoints."""
import pytest
from unittest.mock import AsyncMock, patch

from tests.conftest import SAMPLE_GARMENT_URL, SAMPLE_PERSON_URL


@pytest.mark.asyncio
async def test_single_tryon_missing_body(client):
    resp = await client.post("/tryon/single", json={})
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_single_tryon_success(client, mock_hf_tryon):
    resp = await client.post("/tryon/single", json={
        "person_image_url": SAMPLE_PERSON_URL,
        "garment_image_url": SAMPLE_GARMENT_URL,
        "category": "topwear",
        "pose": "front",
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["success"] is True
    assert "result_image_url" in data
    assert data["cached"] is False


@pytest.mark.asyncio
async def test_single_tryon_cache_hit(client, mock_hf_tryon):
    """Second identical request should return cached=True."""
    with patch("routers.tryon.get_tryon_result") as mock_cache:
        mock_cache.return_value = "https://cdn.example.com/cached.png"
        resp = await client.post("/tryon/single", json={
            "person_image_url": SAMPLE_PERSON_URL,
            "garment_image_url": SAMPLE_GARMENT_URL,
            "category": "topwear",
            "pose": "front",
        })
    assert resp.status_code == 200
    data = resp.json()
    assert data["cached"] is True
    mock_hf_tryon.assert_not_called()


@pytest.mark.asyncio
async def test_chain_tryon_too_many_garments(client):
    resp = await client.post("/tryon/chain", json={
        "person_image_url": SAMPLE_PERSON_URL,
        "garments": [
            {"garment_image_url": f"https://img.example.com/{i}.jpg", "category": "topwear"}
            for i in range(6)   # 6 > max 5
        ],
    })
    assert resp.status_code == 400


@pytest.mark.asyncio
async def test_chain_tryon_success(client):
    with patch("routers.tryon.chain_tryon", new_callable=AsyncMock) as mock_chain:
        mock_chain.return_value = (
            "https://cdn.example.com/final.png",
            ["https://cdn.example.com/layer1.png"],
        )
        resp = await client.post("/tryon/chain", json={
            "person_image_url": SAMPLE_PERSON_URL,
            "garments": [
                {"garment_image_url": SAMPLE_GARMENT_URL, "category": "topwear"},
                {"garment_image_url": "https://img.example.com/jeans.jpg", "category": "bottomwear"},
            ],
        })

    assert resp.status_code == 200
    data = resp.json()
    assert data["success"] is True
    assert data["total_garments"] == 2
    assert "final_image_url" in data


@pytest.mark.asyncio
async def test_chain_tryon_garment_ordering(client):
    """Garments must be reordered: topwear → bottomwear → footwear."""
    with patch("routers.tryon.chain_tryon", new_callable=AsyncMock) as mock_chain:
        mock_chain.return_value = ("https://cdn.example.com/out.png", [])
        await client.post("/tryon/chain", json={
            "person_image_url": SAMPLE_PERSON_URL,
            "garments": [
                {"garment_image_url": "https://img.example.com/shoes.jpg", "category": "footwear"},
                {"garment_image_url": "https://img.example.com/shirt.jpg", "category": "topwear"},
                {"garment_image_url": "https://img.example.com/jeans.jpg", "category": "bottomwear"},
            ],
        })
        # chain_tryon should receive garments in correct order
        call_args = mock_chain.call_args
        garments  = call_args.kwargs.get("garments") or call_args.args[1]
        categories = [g.category for g in garments]
        assert categories == ["topwear", "bottomwear", "footwear"]
