"""Tests for /products endpoints."""
import pytest
from unittest.mock import MagicMock, patch

from tests.conftest import SAMPLE_PRODUCTS


@pytest.mark.asyncio
async def test_list_products_returns_200(client, mock_supabase):
    mock_supabase.table.return_value.select.return_value.order.return_value \
        .range.return_value.execute.return_value = MagicMock(data=SAMPLE_PRODUCTS, count=3)

    resp = await client.get("/products/")
    assert resp.status_code == 200
    data = resp.json()
    assert "products" in data
    assert "total" in data


@pytest.mark.asyncio
async def test_list_products_category_filter(client, mock_supabase):
    resp = await client.get("/products/?category=topwear")
    assert resp.status_code == 200


@pytest.mark.asyncio
async def test_list_products_pagination(client, mock_supabase):
    resp = await client.get("/products/?page=2&limit=10")
    assert resp.status_code == 200
    data = resp.json()
    assert data["page"] == 2
    assert data["limit"] == 10


@pytest.mark.asyncio
async def test_get_product_not_found(client, mock_supabase):
    mock_supabase.table.return_value.select.return_value.eq.return_value \
        .single.return_value.execute.return_value = MagicMock(data=None)

    resp = await client.get("/products/nonexistent_id")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_get_product_success(client, mock_supabase):
    mock_supabase.table.return_value.select.return_value.eq.return_value \
        .single.return_value.execute.return_value = MagicMock(data=SAMPLE_PRODUCTS[0])

    resp = await client.get("/products/prod_001")
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == "prod_001"
    assert data["name"] == "Blue Cotton Shirt"


@pytest.mark.asyncio
async def test_search_products_missing_query(client):
    resp = await client.get("/products/search")
    assert resp.status_code == 422     # q is required


@pytest.mark.asyncio
async def test_search_products_returns_results(client, mock_supabase):
    mock_supabase.table.return_value.select.return_value.text_search.return_value \
        .range.return_value.execute.return_value = MagicMock(data=SAMPLE_PRODUCTS[:2], count=2)

    resp = await client.get("/products/search?q=blue+shirt")
    assert resp.status_code == 200


@pytest.mark.asyncio
async def test_categories_endpoint(client):
    resp = await client.get("/products/categories")
    assert resp.status_code == 200
    data = resp.json()
    assert "categories" in data
    cat_ids = [c["id"] for c in data["categories"]]
    assert "topwear" in cat_ids
    assert "ethnic" in cat_ids


@pytest.mark.asyncio
async def test_brands_endpoint(client, mock_supabase):
    mock_supabase.table.return_value.select.return_value.not_.return_value \
        .is_.return_value.execute.return_value = MagicMock(
            data=[{"brand": "Roadster"}, {"brand": "Levi's"}, {"brand": "Adidas"}]
        )

    resp = await client.get("/products/brands")
    assert resp.status_code == 200
    data = resp.json()
    assert "brands" in data


@pytest.mark.asyncio
async def test_limit_max_100(client):
    resp = await client.get("/products/?limit=200")
    assert resp.status_code == 422    # limit capped at 100
