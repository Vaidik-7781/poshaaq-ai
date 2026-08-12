"""
Verify Seed.
Sanity-checks that scripts/seed_products.py actually worked — products
exist, have valid image URLs that resolve, and categories are populated
correctly. Run this immediately after seeding, before assuming the
catalog is functional.

Usage:
  python scripts/verify_seed.py
  python scripts/verify_seed.py --sample-images 20   # also HTTP-check N images
"""
import argparse
import logging
import os
import sys
from collections import Counter
from pathlib import Path

import httpx
from dotenv import load_dotenv
from supabase import create_client

sys.path.insert(0, str(Path(__file__).parent.parent))
load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_KEY = os.environ["SUPABASE_SERVICE_KEY"]


def verify(sample_images: int = 10) -> bool:
    client = create_client(SUPABASE_URL, SUPABASE_KEY)
    all_ok = True

    print("\n" + "=" * 60)
    print("SEED VERIFICATION REPORT")
    print("=" * 60)

    # ── 1. Total count ──────────────────────────────────────────
    try:
        result = client.table("products").select("id", count="exact").execute()
        total = result.count or 0
        print(f"\n[1] Total products in DB: {total}")
        if total == 0:
            print("    ✗ FAIL — no products found. Run scripts/seed_products.py first.")
            return False
        elif total < 100:
            print(f"    ⚠ WARNING — only {total} products. Catalog will feel sparse for a demo.")
        else:
            print(f"    ✓ OK")
    except Exception as exc:
        print(f"    ✗ FAIL — could not query products table: {exc}")
        return False

    # ── 2. Category distribution ────────────────────────────────
    try:
        rows = client.table("products").select("category").execute().data or []
        counts = Counter(r["category"] for r in rows)
        print(f"\n[2] Category distribution:")
        expected_cats = {"topwear", "bottomwear", "footwear", "accessory", "ethnic"}
        for cat in sorted(expected_cats):
            n = counts.get(cat, 0)
            status = "✓" if n > 0 else "✗ MISSING"
            print(f"    {cat:12s}: {n:5d}  {status}")
            if n == 0:
                all_ok = False
        missing_cats = expected_cats - set(counts.keys())
        if missing_cats:
            print(f"    ⚠ WARNING — categories with zero products: {missing_cats}")
            print(f"      Tabs for these categories will show empty in the catalog UI.")
    except Exception as exc:
        print(f"    ✗ FAIL — could not check categories: {exc}")
        all_ok = False

    # ── 3. Required fields present ──────────────────────────────
    try:
        sample = client.table("products").select("id,name,image_url,price").limit(200).execute().data or []
        missing_image  = [p["id"] for p in sample if not p.get("image_url")]
        missing_name   = [p["id"] for p in sample if not p.get("name")]
        missing_price  = [p["id"] for p in sample if p.get("price") is None]

        print(f"\n[3] Field completeness (sample of {len(sample)}):")
        print(f"    Missing image_url: {len(missing_image)}  {'✓' if not missing_image else '✗ FAIL'}")
        print(f"    Missing name:      {len(missing_name)}  {'✓' if not missing_name else '✗ FAIL'}")
        print(f"    Missing price:     {len(missing_price)}  {'⚠ WARNING' if missing_price else '✓'}")

        if missing_image or missing_name:
            all_ok = False
    except Exception as exc:
        print(f"    ✗ FAIL — could not check field completeness: {exc}")
        all_ok = False

    # ── 4. Image URLs actually resolve (spot check) ─────────────
    if sample_images > 0:
        try:
            sample = client.table("products").select("id,image_url").limit(sample_images).execute().data or []
            print(f"\n[4] HTTP-checking {len(sample)} sample image URLs:")
            broken = 0
            for p in sample:
                url = p.get("image_url", "")
                try:
                    resp = httpx.head(url, timeout=10, follow_redirects=True)
                    ok = resp.status_code == 200
                except Exception:
                    ok = False
                if not ok:
                    broken += 1
                    print(f"    ✗ BROKEN: {url[:80]}")
            if broken == 0:
                print(f"    ✓ All {len(sample)} sample images resolve correctly")
            else:
                print(f"    ✗ FAIL — {broken}/{len(sample)} sample images are broken/unreachable")
                all_ok = False
        except Exception as exc:
            print(f"    ✗ FAIL — could not check image URLs: {exc}")
            all_ok = False

    # ── 5. Storage bucket sanity ─────────────────────────────────
    try:
        bucket_files = client.storage.from_("poshaaq-assets").list("products", {"limit": 1})
        print(f"\n[5] Supabase Storage 'products/' folder accessible: ✓")
    except Exception as exc:
        print(f"\n[5] Supabase Storage check failed: {exc}")
        print(f"    Check that bucket 'poshaaq-assets' exists and is set to Public.")
        all_ok = False

    print("\n" + "=" * 60)
    if all_ok:
        print("RESULT: ✓ Seed looks good. Catalog should work in the frontend.")
    else:
        print("RESULT: ✗ Issues found above. Fix before testing /catalog or /tryon.")
    print("=" * 60 + "\n")

    return all_ok


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Verify product seed data integrity")
    parser.add_argument("--sample-images", type=int, default=10, help="Number of image URLs to HTTP-check (0 to skip)")
    args = parser.parse_args()

    ok = verify(sample_images=args.sample_images)
    sys.exit(0 if ok else 1)
