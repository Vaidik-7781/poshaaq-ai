"""
seed_products.py
One-time script to seed Supabase products table from
Kaggle Fashion Product Images Dataset.

Dataset: kaggle.com/datasets/paramaggarwal/fashion-product-images-dataset
Download: kaggle datasets download paramaggarwal/fashion-product-images-dataset

Usage:
  pip install kaggle supabase pandas Pillow httpx
  kaggle datasets download paramaggarwal/fashion-product-images-dataset -p ./data/kaggle
  unzip ./data/kaggle/fashion-product-images-dataset.zip -d ./data/kaggle/
  python scripts/seed_products.py
"""
import asyncio
import csv
import io
import logging
import os
import sys
import time
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from PIL import Image
from supabase import create_client

load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_KEY = os.environ["SUPABASE_SERVICE_KEY"]

DATASET_DIR  = Path("./data/kaggle")
IMAGES_DIR   = DATASET_DIR / "fashion-product-images-small" / "images"
STYLES_CSV   = DATASET_DIR / "styles.csv"

BATCH_SIZE   = 50     # rows per Supabase upsert batch
MAX_PRODUCTS = 10_000  # set to None for all 44k

# ── Category mapping ──────────────────────────────────────────────────────────

MASTER_TO_CATEGORY = {
    "Topwear":      "topwear",
    "Bottomwear":   "bottomwear",
    "Footwear":     "footwear",
    "Accessories":  "accessory",
    "Watches":      "accessory",
    "Bags":         "accessory",
    "Belts":        "accessory",
    "Headwear":     "accessory",
    "Socks":        "accessory",
    "Dress":        "topwear",
    "Innerwear":    "topwear",
    "Ethnic Dress": "ethnic",
    "Saree":        "ethnic",
    "Kurtas":       "ethnic",
}

SUB_CATEGORY_MAP = {
    "Shirts":          "shirts",
    "Tshirts":         "t-shirts",
    "Tops":            "tops",
    "Jackets":         "jackets",
    "Sweatshirts":     "hoodies",
    "Jeans":           "jeans",
    "Track Pants":     "track-pants",
    "Trousers":        "trousers",
    "Shorts":          "shorts",
    "Skirts":          "skirts",
    "Casual Shoes":    "sneakers",
    "Sports Shoes":    "sports-shoes",
    "Formal Shoes":    "formal-shoes",
    "Sandals":         "sandals",
    "Flats":           "flats",
    "Heels":           "heels",
    "Kurtas":          "kurta",
    "Sarees":          "saree",
    "Ethnic Dresses":  "ethnic-dress",
    "Watches":         "watches",
    "Bags":            "bags",
    "Caps":            "caps",
}

FABRIC_KEYWORDS = {
    "cotton": "cotton",
    "silk":   "silk",
    "wool":   "wool",
    "linen":  "linen",
    "denim":  "denim",
    "polyester": "polyester",
    "nylon":  "nylon",
    "rayon":  "rayon",
    "lycra":  "lycra",
    "chiffon":"chiffon",
    "velvet": "velvet",
}


def infer_fabric(name: str, sub_type: str) -> str:
    text = (name + " " + sub_type).lower()
    for keyword, fabric in FABRIC_KEYWORDS.items():
        if keyword in text:
            return fabric
    if "denim" in text or "jeans" in text.lower():
        return "denim"
    return "cotton"     # default


# ── Image upload ──────────────────────────────────────────────────────────────

def upload_image_to_supabase(client, image_path: Path, product_id: str) -> str | None:
    """Resize image and upload to Supabase Storage. Returns public URL."""
    try:
        img = Image.open(image_path).convert("RGB")
        img = img.resize((400, 500), Image.LANCZOS)     # standardise size

        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=85)
        data = buf.getvalue()

        storage_path = f"products/{product_id}.jpg"
        client.storage.from_("poshaaq-assets").upload(
            path=storage_path,
            file=data,
            file_options={"content-type": "image/jpeg", "upsert": "true"},
        )
        return client.storage.from_("poshaaq-assets").get_public_url(storage_path)
    except Exception as e:
        logger.warning(f"Image upload failed for {product_id}: {e}")
        return None


# ── Main seeder ───────────────────────────────────────────────────────────────

def seed():
    client = create_client(SUPABASE_URL, SUPABASE_KEY)
    logger.info("Supabase connected")

    if not STYLES_CSV.exists():
        logger.error(f"styles.csv not found at {STYLES_CSV}")
        sys.exit(1)

    df = pd.read_csv(STYLES_CSV, on_bad_lines="skip")
    logger.info(f"Loaded {len(df)} rows from styles.csv")

    if MAX_PRODUCTS:
        df = df.head(MAX_PRODUCTS)

    rows       = []
    uploaded   = 0
    skipped    = 0
    batch_num  = 0

    for _, row in df.iterrows():
        product_id = str(row.get("id", "")).strip()
        if not product_id:
            skipped += 1
            continue

        image_path = IMAGES_DIR / f"{product_id}.jpg"
        if not image_path.exists():
            skipped += 1
            continue

        master_cat  = str(row.get("masterCategory", ""))
        article_type = str(row.get("articleType", ""))
        category    = MASTER_TO_CATEGORY.get(master_cat, "topwear")
        sub_cat     = SUB_CATEGORY_MAP.get(article_type, article_type.lower())

        name        = str(row.get("productDisplayName", article_type))
        brand       = str(row.get("brandName", ""))
        color       = str(row.get("baseColour", ""))
        gender      = str(row.get("gender", "unisex")).lower()
        fabric      = infer_fabric(name, article_type)

        # upload image
        image_url = upload_image_to_supabase(client, image_path, product_id)
        if not image_url:
            skipped += 1
            continue

        rows.append({
            "id":             product_id,
            "name":           name,
            "brand":          brand if brand and brand != "nan" else None,
            "category":       category,
            "sub_category":   sub_cat,
            "gender":         gender,
            "price":          round(float(row.get("price", 999)) if "price" in df.columns else 999, 2),
            "color":          color if color and color != "nan" else None,
            "fabric_type":    fabric,
            "image_url":      image_url,
            "dataset_source": "kaggle_fashion",
        })

        uploaded += 1

        # batch upsert
        if len(rows) >= BATCH_SIZE:
            batch_num += 1
            _upsert_batch(client, rows, batch_num)
            rows = []
            time.sleep(0.2)   # avoid Supabase rate limits

    # flush remaining
    if rows:
        batch_num += 1
        _upsert_batch(client, rows, batch_num)

    logger.info(f"Done. Uploaded: {uploaded} | Skipped: {skipped} | Batches: {batch_num}")


def _upsert_batch(client, rows: list, batch_num: int):
    try:
        client.table("products").upsert(rows).execute()
        logger.info(f"Batch {batch_num}: {len(rows)} rows upserted")
    except Exception as e:
        logger.error(f"Batch {batch_num} failed: {e}")


if __name__ == "__main__":
    seed()
