"""
Catalog Service.
Smart query layer on top of the multi-source Supabase products table.
Provides:
  - paginated filtered queries
  - full-text search
  - category/subcategory stats per dataset source
  - random sample (for "discover" / homepage editorial grid)
  - gender-smart defaults
"""
import logging
from typing import Optional

from utils.supabase_client import get_client

logger = logging.getLogger(__name__)

# ── Dataset source labels for the UI ─────────────────────────────────────────
SOURCE_LABELS = {
    "ashraq/fashion-product-images-small":          "Myntra India",
    "ivanleomk/asos-fashion-dataset":               "ASOS",
    "Codatta/Fashion-1K":                            "Codatta",
    "prithivMLmods/Shoe-Net-10K":                   "Shoe-Net",
    "keremberke/shoe-classification":               "Shoe Archive",
    "ceyda/fashion-products-small":                 "Fashion Catalog",
    "TheFatBallerina/flipkart-data-indian":         "Flipkart",
    "akshatmehta98/Flipkart-Dataset":               "Flipkart",
    "detection-datasets/fashionpedia":              "Fashionpedia",
    "Fashion-Intelligence/ST-Net-dataset":          "ST-Net",
    "pixta-ai/e-commerce-apparel-dataset-for-ai-ml":"PIXTA",
}

# Complete category→subcategory tree
CATEGORY_TREE = {
    "topwear":    ["shirts","t-shirts","tops","hoodies","jackets","blazers","sweaters","coats","kurta"],
    "bottomwear": ["jeans","trousers","track-pants","shorts","skirts","joggers","palazzo","leggings"],
    "footwear":   ["sneakers","formal-shoes","sports-shoes","sandals","loafers","boots","flats","heels","mojari"],
    "accessory":  ["watches","bags","caps","belts","sunglasses","wallets","scarves","ties","jewellery"],
    "ethnic":     ["kurta","saree","lehenga","sherwani","salwar","anarkali","ethnic-dress","dupatta","dhoti"],
}

GENDER_OPTIONS = ["male", "female", "boys", "girls", "unisex"]


def list_products(
    category:     Optional[str] = None,
    sub_category: Optional[str] = None,
    gender:       Optional[str] = None,
    brand:        Optional[str] = None,
    color:        Optional[str] = None,
    min_price:    Optional[float] = None,
    max_price:    Optional[float] = None,
    dataset_source: Optional[str] = None,
    page:         int = 1,
    limit:        int = 20,
) -> dict:
    client = get_client()
    offset = (page - 1) * limit
    query  = client.table("products").select("*", count="exact")

    if category:
        query = query.eq("category", category.lower())
    if sub_category:
        query = query.eq("sub_category", sub_category.lower())
    if gender and gender.lower() not in ("all", "unisex"):
        query = query.in_("gender", [gender.lower(), "unisex"])
    if brand:
        query = query.ilike("brand", f"%{brand}%")
    if color:
        query = query.ilike("color", f"%{color}%")
    if min_price is not None:
        query = query.gte("price", min_price)
    if max_price is not None:
        query = query.lte("price", max_price)
    if dataset_source:
        query = query.eq("dataset_source", dataset_source)

    result = query.order("created_at", desc=True).range(offset, offset + limit - 1).execute()
    total  = result.count or 0
    products = _enrich(result.data or [])
    return {"products": products, "total": total, "page": page, "limit": limit, "has_more": (offset + limit) < total}


def search_products(q: str, gender: Optional[str] = None, page: int = 1, limit: int = 20) -> dict:
    client = get_client()
    offset = (page - 1) * limit
    query  = client.table("products").select("*", count="exact").text_search("fts", q)

    if gender and gender.lower() not in ("all", "unisex"):
        query = query.in_("gender", [gender.lower(), "unisex"])

    result = query.range(offset, offset + limit - 1).execute()
    total  = result.count or 0
    return {"products": _enrich(result.data or []), "total": total, "page": page, "limit": limit, "has_more": (offset + limit) < total}


def get_random_products(n: int = 12, category: Optional[str] = None) -> list[dict]:
    """Random sample for homepage editorial grid."""
    client = get_client()
    try:
        query = client.table("products").select("*")
        if category:
            query = query.eq("category", category)
        # Supabase doesn't have RANDOM() but we can use order by id with offset trick
        result = query.limit(n * 10).execute()
        import random
        rows = result.data or []
        random.shuffle(rows)
        return _enrich(rows[:n])
    except Exception as exc:
        logger.error(f"Random products failed: {exc}")
        return []


def get_catalog_stats() -> dict:
    """Return counts per category, gender, and dataset source — for dashboard and UI badges."""
    client = get_client()
    stats  = {"by_category": {}, "by_gender": {}, "by_source": {}, "total": 0}

    try:
        # total
        r = client.table("products").select("id", count="exact").execute()
        stats["total"] = r.count or 0

        # by category
        for cat in CATEGORY_TREE:
            r = client.table("products").select("id", count="exact").eq("category", cat).execute()
            stats["by_category"][cat] = r.count or 0

        # by gender
        for g in GENDER_OPTIONS:
            r = client.table("products").select("id", count="exact").eq("gender", g).execute()
            stats["by_gender"][g] = r.count or 0

        # by source
        for src, label in SOURCE_LABELS.items():
            r = client.table("products").select("id", count="exact").eq("dataset_source", src).execute()
            count = r.count or 0
            if count > 0:
                stats["by_source"][label] = count

    except Exception as exc:
        logger.error(f"Stats query failed: {exc}")

    return stats


def get_brands(category: Optional[str] = None) -> list[str]:
    client = get_client()
    try:
        query = client.table("products").select("brand").not_.is_("brand", "null")
        if category:
            query = query.eq("category", category)
        result = query.execute()
        return sorted(set(r["brand"] for r in (result.data or []) if r.get("brand")))
    except Exception:
        return []


def _enrich(products: list[dict]) -> list[dict]:
    """Add source_label field and clean up None prices."""
    for p in products:
        src = p.get("dataset_source", "")
        p["source_label"] = SOURCE_LABELS.get(src, src.split("/")[-1] if src else "")
        if p.get("price") is None:
            p["price"] = 999.0
    return products
