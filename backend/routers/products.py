"""
Products router — powered by multi-source catalog_service.
"""
import logging
from typing import Optional

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from services.catalog_service import (
    CATEGORY_TREE,
    SOURCE_LABELS,
    get_brands,
    get_catalog_stats,
    get_random_products,
    list_products,
    search_products,
)

logger = logging.getLogger(__name__)
router = APIRouter()


class Product(BaseModel):
    id: str
    name: str
    brand: Optional[str] = None
    category: str
    sub_category: Optional[str] = None
    gender: Optional[str] = None
    price: Optional[float] = None
    original_price: Optional[float] = None
    color: Optional[str] = None
    fabric_type: Optional[str] = None
    image_url: str
    source_url: Optional[str] = None
    dataset_source: Optional[str] = None
    source_label: Optional[str] = None


# ── Endpoints ─────────────────────────────────────────────────────────────────

@router.get("/", summary="List products with filters")
async def list_products_endpoint(
    category:       Optional[str]   = Query(None),
    sub_category:   Optional[str]   = Query(None),
    gender:         Optional[str]   = Query(None),
    brand:          Optional[str]   = Query(None),
    color:          Optional[str]   = Query(None),
    min_price:      Optional[float] = Query(None),
    max_price:      Optional[float] = Query(None),
    dataset_source: Optional[str]   = Query(None, description="Filter to a specific HF dataset ID"),
    page:           int             = Query(1,  ge=1),
    limit:          int             = Query(20, ge=1, le=100),
):
    try:
        return list_products(
            category=category, sub_category=sub_category, gender=gender,
            brand=brand, color=color, min_price=min_price, max_price=max_price,
            dataset_source=dataset_source, page=page, limit=limit,
        )
    except Exception as exc:
        logger.error(f"Product list error: {exc}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/search", summary="Full-text search")
async def search_endpoint(
    q:      str           = Query(..., min_length=1),
    gender: Optional[str] = Query(None),
    page:   int           = Query(1,  ge=1),
    limit:  int           = Query(20, ge=1, le=100),
):
    try:
        return search_products(q=q, gender=gender, page=page, limit=limit)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/random", summary="Random products for homepage")
async def random_products(
    n:        int           = Query(12, ge=1, le=50),
    category: Optional[str] = Query(None),
):
    return {"products": get_random_products(n=n, category=category)}


@router.get("/stats", summary="Catalog stats: counts by category, gender, source")
async def catalog_stats():
    """
    Returns product counts broken down by:
      - category (topwear/bottomwear/footwear/accessory/ethnic)
      - gender (male/female/boys/girls/unisex)
      - dataset_source (which of the 11 HF datasets)
      - total

    Use this to render the category tab badges and verify seeding worked.
    """
    return get_catalog_stats()


@router.get("/categories", summary="Category + subcategory tree")
async def get_categories():
    return {
        "categories": [
            {"id": cat, "label": cat.title(), "sub_categories": subs}
            for cat, subs in CATEGORY_TREE.items()
        ]
    }


@router.get("/brands", summary="All available brands")
async def brands_endpoint(category: Optional[str] = Query(None)):
    return {"brands": get_brands(category=category)}


@router.get("/sources", summary="Dataset sources in the catalog")
async def sources_endpoint():
    return {
        "sources": [
            {"id": src, "label": label}
            for src, label in SOURCE_LABELS.items()
        ]
    }


@router.get("/{product_id}", summary="Single product by ID")
async def get_product(product_id: str):
    from utils.supabase_client import get_client
    client = get_client()
    try:
        result = client.table("products").select("*").eq("id", product_id).single().execute()
        if not result.data:
            raise HTTPException(status_code=404, detail="Product not found")
        return result.data
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
