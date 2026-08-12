"""
multi_source_seed.py
Streams 11 HuggingFace fashion datasets directly into Supabase.
ZERO DOWNLOADS — uses HuggingFace datasets-server REST API.
No Kaggle account, no bulk storage, no local disk.

Datasets used (totals ~120k+ products, all categories):
  1. ashraq/fashion-product-images-small   → 44k  Indian Myntra: all cats M/W/B/G
  2. ivanleomk/asos-fashion-dataset        → 504  Western luxury: ASOS/Adidas/Tommy
  3. Codatta/Fashion-1K                    → 1k   VTON garment refs: flat lay/ghost
  4. prithivMLmods/Shoe-Net-10K            → 10k  Footwear specialist
  5. keremberke/shoe-classification        → 3.3k Shoe classification, clean images
  6. ceyda/fashion-products-small          → 44k  512px resized Indian catalog
  7. TheFatBallerina/flipkart-data-indian  → ?    Flipkart Indian products
  8. akshatmehta98/Flipkart-Dataset        → ?    Flipkart with descriptions
  9. detection-datasets/fashionpedia       → 46k  46 fine-grained categories, accessories
  10. Fashion-Intelligence/ST-Net-dataset  → 30k  Upper+lower clothing pairs
  11. pixta-ai/e-commerce-apparel-dataset  → ?    E-commerce apparel

Usage:
  python scripts/multi_source_seed.py
  python scripts/multi_source_seed.py --limit 500   # quick test, 500 per source
  python scripts/multi_source_seed.py --sources 1,2,3  # specific sources only
"""
import argparse
import base64
import hashlib
import io
import logging
import os
import sys
import time
import uuid
from pathlib import Path
from typing import Optional

import httpx
from dotenv import load_dotenv
from PIL import Image
from supabase import create_client, Client

sys.path.insert(0, str(Path(__file__).parent.parent))
load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)-8s %(message)s")
logger = logging.getLogger(__name__)

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_KEY = os.environ["SUPABASE_SERVICE_KEY"]
HF_TOKEN     = os.getenv("HF_TOKEN", "")          # optional — rate limit is higher with token
BUCKET       = "poshaaq-assets"
BATCH_SIZE   = 50
HF_API       = "https://datasets-server.huggingface.co"

# ── Dataset registry ──────────────────────────────────────────────────────────

DATASETS = [
    {
        "id":      1,
        "hf":      "ashraq/fashion-product-images-small",
        "config":  "default",
        "split":   "train",
        "limit":   44_072,
        "label":   "Myntra India (all categories M/W/B/G)",
        "parser":  "ashraq_fashion",
    },
    {
        "id":      2,
        "hf":      "ivanleomk/asos-fashion-dataset",
        "config":  "default",
        "split":   "train",
        "limit":   504,
        "label":   "ASOS Western Luxury",
        "parser":  "asos_fashion",
    },
    {
        "id":      3,
        "hf":      "Codatta/Fashion-1K",
        "config":  "default",
        "split":   "train",
        "limit":   1_000,
        "label":   "Codatta VTON Garment References",
        "parser":  "codatta_fashion",
    },
    {
        "id":      4,
        "hf":      "prithivMLmods/Shoe-Net-10K",
        "config":  "default",
        "split":   "train",
        "limit":   10_000,
        "label":   "Shoe-Net 10K Footwear",
        "parser":  "shoe_net",
    },
    {
        "id":      5,
        "hf":      "keremberke/shoe-classification",
        "config":  "full",
        "split":   "train",
        "limit":   3_300,
        "label":   "Shoe Classification Dataset",
        "parser":  "shoe_classification",
    },
    {
        "id":      6,
        "hf":      "ceyda/fashion-products-small",
        "config":  "default",
        "split":   "train",
        "limit":   44_072,
        "label":   "Fashion Products 512px (Indian catalog)",
        "parser":  "ceyda_fashion",
    },
    {
        "id":      7,
        "hf":      "TheFatBallerina/flipkart-data-indian",
        "config":  "default",
        "split":   "train",
        "limit":   5_000,
        "label":   "Flipkart Indian Products",
        "parser":  "flipkart_indian",
    },
    {
        "id":      8,
        "hf":      "akshatmehta98/Flipkart-Dataset",
        "config":  "default",
        "split":   "train",
        "limit":   5_000,
        "label":   "Flipkart Dataset with Descriptions",
        "parser":  "flipkart_akshat",
    },
    {
        "id":      9,
        "hf":      "detection-datasets/fashionpedia",
        "config":  "default",
        "split":   "train",
        "limit":   45_623,
        "label":   "Fashionpedia (46 fine-grained categories, accessories)",
        "parser":  "fashionpedia",
    },
    {
        "id":      10,
        "hf":      "Fashion-Intelligence/ST-Net-dataset",
        "config":  "default",
        "split":   "train",
        "limit":   30_876,
        "label":   "ST-Net Upper+Lower Clothing Pairs",
        "parser":  "stnet",
    },
    {
        "id":      11,
        "hf":      "pixta-ai/e-commerce-apparel-dataset-for-ai-ml",
        "config":  "default",
        "split":   "train",
        "limit":   5_000,
        "label":   "PIXTA E-Commerce Apparel",
        "parser":  "pixta_apparel",
    },
]


# ── Category mappings ─────────────────────────────────────────────────────────

MASTER_TO_POSHAAQ = {
    "Topwear": "topwear", "Apparel": "topwear", "Shirts": "topwear",
    "Tops": "topwear", "T-Shirts": "topwear", "Jackets": "topwear",
    "Bottomwear": "bottomwear", "Pants": "bottomwear", "Jeans": "bottomwear",
    "Trousers": "bottomwear", "Shorts": "bottomwear", "Skirts": "bottomwear",
    "Footwear": "footwear", "Shoes": "footwear", "Sandals": "footwear",
    "Accessories": "accessory", "Watches": "accessory", "Bags": "accessory",
    "Bags and Clutches": "accessory", "Belts": "accessory", "Caps": "accessory",
    "Ethnic Dress": "ethnic", "Kurtas": "ethnic", "Sarees": "ethnic",
    "Lehenga": "ethnic", "Sherwani": "ethnic", "Dupatta": "ethnic",
    "Dress": "topwear", "Innerwear": "topwear",
    # Fashionpedia categories
    "shirt, blouse": "topwear", "top, t-shirt, sweatshirt": "topwear",
    "sweater": "topwear", "jacket": "topwear", "vest": "topwear",
    "pants": "bottomwear", "shorts": "bottomwear", "skirt": "bottomwear",
    "coat": "topwear", "dress": "topwear", "jumpsuit": "topwear",
    "glasses": "accessory", "hat": "accessory", "tie": "accessory",
    "glove": "accessory", "watch": "accessory", "belt": "accessory",
    "shoe": "footwear", "bag, wallet": "accessory", "scarf": "accessory",
}

SUBCATEGORY_MAP = {
    "Shirts": "shirts", "Tshirts": "t-shirts", "Tops": "tops",
    "Jackets": "jackets", "Sweatshirts": "hoodies",
    "Jeans": "jeans", "Track Pants": "track-pants", "Trousers": "trousers",
    "Shorts": "shorts", "Skirts": "skirts",
    "Casual Shoes": "sneakers", "Sports Shoes": "sports-shoes",
    "Formal Shoes": "formal-shoes", "Sandals": "sandals",
    "Kurtas": "kurta", "Sarees": "saree", "Lehenga": "lehenga",
    "Sherwani": "sherwani", "Watches": "watches", "Bags": "bags", "Caps": "caps",
}

FASHIONPEDIA_CATEGORIES = [
    "shirt, blouse", "top, t-shirt, sweatshirt", "sweater", "cardigan",
    "jacket", "vest", "pants", "shorts", "skirt", "coat", "dress",
    "jumpsuit", "cape", "glasses", "hat", "headband, head covering, hair accessory",
    "tie", "glove", "watch", "belt", "leg warmer", "tights, stockings",
    "sock", "shoe", "bag, wallet", "scarf",
]


# ── HuggingFace API helpers ───────────────────────────────────────────────────

def hf_headers() -> dict:
    h = {"Accept": "application/json"}
    if HF_TOKEN:
        h["Authorization"] = f"Bearer {HF_TOKEN}"
    return h


def fetch_rows(dataset: str, config: str, split: str, offset: int, length: int = 100) -> list[dict]:
    """Fetch rows from HF datasets-server API. Returns list of row dicts."""
    url = f"{HF_API}/rows"
    params = {"dataset": dataset, "config": config, "split": split,
              "offset": offset, "length": length}
    for attempt in range(3):
        try:
            resp = httpx.get(url, params=params, headers=hf_headers(), timeout=60)
            if resp.status_code == 200:
                data = resp.json()
                return [row["row"] for row in data.get("rows", [])]
            elif resp.status_code == 404:
                logger.warning(f"Dataset {dataset} config={config} split={split} not found at offset {offset}")
                return []
            else:
                logger.warning(f"HF API {resp.status_code} for {dataset} offset={offset}")
        except Exception as exc:
            logger.warning(f"HF API error attempt {attempt+1}: {exc}")
        time.sleep(2 * (attempt + 1))
    return []


def get_dataset_info(dataset: str, config: str) -> dict:
    """Get dataset splits info from HF API."""
    url = f"{HF_API}/splits"
    try:
        resp = httpx.get(url, params={"dataset": dataset, "config": config},
                         headers=hf_headers(), timeout=30)
        if resp.status_code == 200:
            return resp.json()
    except Exception:
        pass
    return {}


# ── Image helpers ─────────────────────────────────────────────────────────────

def extract_image_from_row(image_field) -> Optional[bytes]:
    """
    Extract image bytes from a HF row's image field.
    The image field, as returned by the datasets-server /rows API, can be:
      - dict with "src" key (a CDN URL) + height/width  ← most common shape
      - dict with "url" key
      - dict with "bytes" key (base64 encoded) — rare via this API, but handled
      - plain string URL
      - None
    """
    if image_field is None:
        return None

    url_to_fetch = None

    if isinstance(image_field, dict):
        if image_field.get("bytes"):
            try:
                return base64.b64decode(image_field["bytes"])
            except Exception:
                pass
        # "src" is what HF's datasets-server actually returns for Image columns
        url_to_fetch = image_field.get("src") or image_field.get("url")
    elif isinstance(image_field, str) and image_field.startswith("http"):
        url_to_fetch = image_field

    if url_to_fetch:
        for attempt in range(2):
            try:
                resp = httpx.get(url_to_fetch, timeout=20, follow_redirects=True,
                                  headers={"User-Agent": "Mozilla/5.0"})
                if resp.status_code == 200 and resp.content:
                    return resp.content
            except Exception:
                pass
            time.sleep(1)

    return None


def resize_and_upload(client: Client, img_bytes: bytes, product_id: str) -> Optional[str]:
    """Resize image to 400x500 and upload to Supabase Storage."""
    try:
        img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
        img = img.resize((400, 500), Image.LANCZOS)
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=85)
        data = buf.getvalue()

        storage_path = f"products/{product_id}.jpg"
        client.storage.from_(BUCKET).upload(
            path=storage_path,
            file=data,
            file_options={"content-type": "image/jpeg", "upsert": "true"},
        )
        return client.storage.from_(BUCKET).get_public_url(storage_path)
    except Exception as exc:
        logger.debug(f"Image upload failed for {product_id}: {exc}")
        return None


def dedup_id(source: str, raw_id) -> str:
    """Generate a deterministic unique product ID from source + raw id."""
    key = f"{source}:{raw_id}"
    return hashlib.md5(key.encode()).hexdigest()[:16]


# ── Parser functions — one per dataset ───────────────────────────────────────

def parse_ashraq_fashion(row: dict) -> Optional[dict]:
    master  = row.get("masterCategory", "")
    article = row.get("articleType", "")
    return {
        "name":         row.get("productDisplayName", article),
        "brand":        row.get("brandName"),
        "category":     MASTER_TO_POSHAAQ.get(master, "topwear"),
        "sub_category": SUBCATEGORY_MAP.get(article, article.lower() if article else None),
        "gender":       (row.get("gender") or "unisex").lower(),
        "color":        row.get("baseColour"),
        "price":        float(row.get("price", 999)) if row.get("price") else 999.0,
        "fabric_type":  None,
        "image_field":  row.get("image"),
        "raw_id":       str(row.get("id", uuid.uuid4().hex)),
    }


def parse_asos_fashion(row: dict) -> Optional[dict]:
    title = row.get("title", "")
    price_str = row.get("price", "").replace("SGD$", "").replace(",", "").strip()
    try:
        price_inr = float(price_str) * 62  # SGD to INR approx
    except Exception:
        price_inr = 1999.0

    # infer category from title keywords
    title_l = title.lower()
    cat, sub = "topwear", "tops"
    if any(k in title_l for k in ["jeans", "trouser", "jogger", "short", "skirt", "pant"]):
        cat, sub = "bottomwear", "trousers"
    elif any(k in title_l for k in ["shoe", "trainer", "sneaker", "boot", "sandal"]):
        cat, sub = "footwear", "sneakers"
    elif any(k in title_l for k in ["bag", "wallet", "cap", "hat", "belt", "watch", "sock"]):
        cat, sub = "accessory", "accessories"
    elif any(k in title_l for k in ["hoodie", "sweatshirt"]):
        sub = "hoodies"
    elif any(k in title_l for k in ["jacket", "coat", "bomber", "harrington"]):
        sub = "jackets"
    elif "shirt" in title_l:
        sub = "shirts"
    elif "t-shirt" in title_l or "tshirt" in title_l:
        sub = "t-shirts"

    return {
        "name":         title,
        "brand":        _extract_asos_brand(title),
        "category":     cat,
        "sub_category": sub,
        "gender":       "unisex",
        "color":        None,
        "price":        round(price_inr, 2),
        "fabric_type":  None,
        "image_field":  row.get("image"),
        "raw_id":       str(row.get("id", uuid.uuid4().hex)),
    }


def _extract_asos_brand(title: str) -> Optional[str]:
    KNOWN = ["adidas", "Tommy Hilfiger", "Tommy Jeans", "Calvin Klein",
             "New Balance", "ASOS DESIGN", "ASOS 4505", "Lacoste",
             "The North Face", "Pull&Bear", "COLLUSION", "Jack & Jones",
             "Hollister", "Marshall Artist", "Topman", "Champion",
             "Weekday", "Brave Soul", "Abercrombie & Fitch", "Dr Denim",
             "Sister Jane", "The Couture Club"]
    for brand in KNOWN:
        if brand.lower() in title.lower():
            return brand
    return "ASOS"


def parse_codatta_fashion(row: dict) -> Optional[dict]:
    category_raw = (row.get("category") or row.get("label") or "").lower()
    cat, sub = "topwear", "tops"
    if "pant" in category_raw or "bottom" in category_raw or "trouser" in category_raw:
        cat, sub = "bottomwear", "trousers"
    elif "shoe" in category_raw or "foot" in category_raw or "sneaker" in category_raw:
        cat, sub = "footwear", "sneakers"
    elif "dress" in category_raw:
        cat, sub = "topwear", "tops"
    return {
        "name":         row.get("title") or row.get("name") or "Fashion Item",
        "brand":        row.get("brand"),
        "category":     cat,
        "sub_category": sub,
        "gender":       "unisex",
        "color":        row.get("color"),
        "price":        float(row.get("price", 1499)),
        "fabric_type":  None,
        "image_field":  row.get("image"),
        "raw_id":       str(row.get("id", uuid.uuid4().hex)),
    }


def parse_shoe_net(row: dict) -> Optional[dict]:
    label = row.get("label") or row.get("class_name") or "shoe"
    return {
        "name":         f"{str(label).title()} Shoe",
        "brand":        None,
        "category":     "footwear",
        "sub_category": "sneakers",
        "gender":       "unisex",
        "color":        None,
        "price":        1999.0,
        "fabric_type":  None,
        "image_field":  row.get("image"),
        "raw_id":       str(row.get("id", uuid.uuid4().hex)),
    }


def parse_shoe_classification(row: dict) -> Optional[dict]:
    label = str(row.get("label", "shoe"))
    sub_map = {"0": "sneakers", "1": "boots", "2": "sandals",
               "3": "formal-shoes", "4": "sports-shoes"}
    return {
        "name":         f"{label.replace('_', ' ').title()}",
        "brand":        None,
        "category":     "footwear",
        "sub_category": sub_map.get(label, "sneakers"),
        "gender":       "unisex",
        "color":        None,
        "price":        1499.0,
        "fabric_type":  None,
        "image_field":  row.get("image"),
        "raw_id":       str(row.get("id", uuid.uuid4().hex)),
    }


def parse_ceyda_fashion(row: dict) -> Optional[dict]:
    # Same schema as ashraq (same underlying dataset, different preprocessing)
    return parse_ashraq_fashion(row)


def parse_flipkart_indian(row: dict) -> Optional[dict]:
    name = row.get("product_name") or row.get("name") or "Fashion Item"
    cat_raw = (row.get("category") or "").lower()
    cat = MASTER_TO_POSHAAQ.get(cat_raw, "topwear")
    price_raw = row.get("discounted_price") or row.get("retail_price") or row.get("price") or "999"
    try:
        price = float(str(price_raw).replace("₹", "").replace(",", "").strip())
    except Exception:
        price = 999.0
    return {
        "name":         name[:200],
        "brand":        row.get("brand"),
        "category":     cat,
        "sub_category": None,
        "gender":       "unisex",
        "color":        None,
        "price":        price,
        "fabric_type":  None,
        "image_field":  row.get("image") or row.get("img_link") or row.get("image_url"),
        "raw_id":       str(row.get("uniq_id") or row.get("id") or uuid.uuid4().hex),
    }


def parse_flipkart_akshat(row: dict) -> Optional[dict]:
    return parse_flipkart_indian(row)


def parse_fashionpedia(row: dict) -> Optional[dict]:
    """
    Fashionpedia has 46 categories with segmentation — we extract the
    dominant category from the objects list and use the whole image.
    """
    objects = row.get("objects") or {}
    cats    = objects.get("category") if isinstance(objects, dict) else []
    primary_cat_idx = cats[0] if cats else 0
    cat_name = (FASHIONPEDIA_CATEGORIES[primary_cat_idx]
                if 0 <= primary_cat_idx < len(FASHIONPEDIA_CATEGORIES)
                else "shirt, blouse")
    poshaaq_cat = MASTER_TO_POSHAAQ.get(cat_name, "accessory")
    return {
        "name":         cat_name.replace(",", "/").title(),
        "brand":        None,
        "category":     poshaaq_cat,
        "sub_category": None,
        "gender":       "unisex",
        "color":        None,
        "price":        999.0,
        "fabric_type":  None,
        "image_field":  row.get("image"),
        "raw_id":       str(row.get("image_id", uuid.uuid4().hex)),
    }


def parse_stnet(row: dict) -> Optional[dict]:
    label = (row.get("label") or row.get("split") or "upper").lower()
    cat   = "topwear" if "upper" in label else "bottomwear"
    sub   = "tops" if cat == "topwear" else "trousers"
    return {
        "name":         f"ST-Net {'Top' if cat=='topwear' else 'Bottom'}",
        "brand":        None,
        "category":     cat,
        "sub_category": sub,
        "gender":       "unisex",
        "color":        None,
        "price":        799.0,
        "fabric_type":  None,
        "image_field":  row.get("image"),
        "raw_id":       str(row.get("id", uuid.uuid4().hex)),
    }


def parse_pixta_apparel(row: dict) -> Optional[dict]:
    cat_raw = (row.get("category") or row.get("label") or "apparel").lower()
    cat, sub = "topwear", "tops"
    if "pant" in cat_raw or "trouser" in cat_raw or "jean" in cat_raw:
        cat, sub = "bottomwear", "jeans"
    elif "shoe" in cat_raw or "foot" in cat_raw:
        cat, sub = "footwear", "sneakers"
    elif "dress" in cat_raw or "skirt" in cat_raw:
        cat, sub = "topwear", "tops"
    return {
        "name":         row.get("product_name") or row.get("title") or "Apparel Item",
        "brand":        row.get("brand"),
        "category":     cat,
        "sub_category": sub,
        "gender":       "unisex",
        "color":        row.get("color"),
        "price":        float(row.get("price", 999)),
        "fabric_type":  None,
        "image_field":  row.get("image"),
        "raw_id":       str(row.get("id", uuid.uuid4().hex)),
    }


PARSERS = {
    "ashraq_fashion":   parse_ashraq_fashion,
    "asos_fashion":     parse_asos_fashion,
    "codatta_fashion":  parse_codatta_fashion,
    "shoe_net":         parse_shoe_net,
    "shoe_classification": parse_shoe_classification,
    "ceyda_fashion":    parse_ceyda_fashion,
    "flipkart_indian":  parse_flipkart_indian,
    "flipkart_akshat":  parse_flipkart_akshat,
    "fashionpedia":     parse_fashionpedia,
    "stnet":            parse_stnet,
    "pixta_apparel":    parse_pixta_apparel,
}


# ── Core seeder ───────────────────────────────────────────────────────────────

def seed_dataset(client: Client, ds_config: dict, max_per_source: int, dry_run: bool) -> dict:
    """Seed a single dataset. Returns summary dict."""
    hf        = ds_config["hf"]
    config    = ds_config["config"]
    split     = ds_config["split"]
    parser_fn = PARSERS[ds_config["parser"]]
    label     = ds_config["label"]
    limit     = min(ds_config["limit"], max_per_source)

    logger.info(f"\n{'='*60}")
    logger.info(f"  DS #{ds_config['id']}: {label}")
    logger.info(f"  Source: {hf}")
    logger.info(f"  Fetching up to {limit:,} rows")
    logger.info(f"{'='*60}")

    inserted  = 0
    skipped   = 0
    errors    = 0
    offset    = 0
    page_size = 100
    batch     = []

    while inserted + skipped < limit:
        rows = fetch_rows(hf, config, split, offset, page_size)
        if not rows:
            logger.info(f"  No more rows at offset={offset}")
            break

        for row in rows:
            if inserted + skipped >= limit:
                break
            try:
                parsed = parser_fn(row)
                if not parsed:
                    skipped += 1
                    continue

                # extract and upload image
                img_bytes = extract_image_from_row(parsed.pop("image_field"))
                raw_id    = parsed.pop("raw_id")
                product_id = dedup_id(hf, raw_id)

                image_url = None
                if img_bytes and not dry_run:
                    image_url = resize_and_upload(client, img_bytes, product_id)

                if not image_url:
                    skipped += 1
                    continue

                batch.append({
                    "id":           product_id,
                    "dataset_source": hf,
                    "image_url":    image_url,
                    **{k: v for k, v in parsed.items() if v is not None},
                })
                inserted += 1

            except Exception as exc:
                logger.debug(f"Row parse/upload error: {exc}")
                errors += 1

            # flush batch
            if len(batch) >= BATCH_SIZE:
                if not dry_run:
                    _upsert_batch(client, batch)
                logger.info(f"  [{hf.split('/')[1]}] ✓ {inserted:5d} inserted | "
                            f"⤫ {skipped} skipped | err {errors}")
                batch = []
                time.sleep(0.1)   # avoid Supabase rate limits

        offset += page_size
        time.sleep(0.3)   # be gentle with HF API

    # flush remaining
    if batch and not dry_run:
        _upsert_batch(client, batch)

    summary = {"dataset": hf, "label": label, "inserted": inserted,
               "skipped": skipped, "errors": errors}
    logger.info(f"  Done: {inserted} inserted, {skipped} skipped, {errors} errors")
    return summary


def _upsert_batch(client: Client, rows: list):
    try:
        client.table("products").upsert(rows).execute()
    except Exception as exc:
        logger.error(f"Batch upsert failed: {exc}")


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Seed POSHAAQ products from 11 HuggingFace datasets")
    parser.add_argument("--limit",    type=int, default=5_000,  help="Max rows per dataset (default: 5000, use 0 for full)")
    parser.add_argument("--sources",  type=str, default="all",  help="Comma-separated source IDs to run (e.g. 1,2,3)")
    parser.add_argument("--dry-run",  action="store_true",      help="Parse only, don't upload to Supabase")
    parser.add_argument("--verify",   action="store_true",      help="After seeding, run verify_seed.py")
    args = parser.parse_args()

    max_per_source = args.limit if args.limit > 0 else 999_999

    if args.sources == "all":
        sources_to_run = [ds["id"] for ds in DATASETS]
    else:
        try:
            sources_to_run = [int(x.strip()) for x in args.sources.split(",")]
        except ValueError:
            print("ERROR: --sources must be comma-separated integers, e.g. --sources 1,2,3")
            sys.exit(1)

    client = create_client(SUPABASE_URL, SUPABASE_KEY)

    overall_start = time.time()
    summaries     = []
    total_inserted = 0

    for ds in DATASETS:
        if ds["id"] not in sources_to_run:
            continue
        try:
            s = seed_dataset(client, ds, max_per_source, args.dry_run)
            summaries.append(s)
            total_inserted += s["inserted"]
        except Exception as exc:
            logger.error(f"Dataset #{ds['id']} failed entirely: {exc}", exc_info=True)

    elapsed = int(time.time() - overall_start)

    print(f"\n{'='*60}")
    print("POSHAAQ MULTI-SOURCE SEED COMPLETE")
    print(f"{'='*60}")
    for s in summaries:
        name = s['dataset'].split('/')[-1]
        print(f"  {name:40s} {s['inserted']:6,} ✓  {s['skipped']:5,} skip")
    print(f"{'─'*60}")
    print(f"  Total inserted: {total_inserted:,}  |  Time: {elapsed}s")
    print(f"{'='*60}")

    if args.verify:
        print("\nRunning verify_seed.py...")
        os.system("python scripts/verify_seed.py --sample-images 5")


if __name__ == "__main__":
    main()
