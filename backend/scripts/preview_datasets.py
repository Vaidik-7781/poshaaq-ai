"""
preview_datasets.py
Preview each of the 11 HuggingFace datasets BEFORE committing to seeding.
Shows: column schema, 3 sample rows, image availability, category coverage.
Run this once to verify each dataset is accessible and has the expected fields.

Usage:
  python scripts/preview_datasets.py                  # preview all 11
  python scripts/preview_datasets.py --id 1           # preview just dataset #1
  python scripts/preview_datasets.py --id 1,3,5       # preview specific ones
  python scripts/preview_datasets.py --check-images   # also fetch 1 image per dataset
"""
import argparse
import base64
import json
import os
import sys
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).parent.parent))

HF_API   = "https://datasets-server.huggingface.co"
HF_TOKEN = os.getenv("HF_TOKEN", "")

DATASETS = [
    {"id":1,  "hf":"ashraq/fashion-product-images-small",          "config":"default", "split":"train",  "label":"Myntra India"},
    {"id":2,  "hf":"ivanleomk/asos-fashion-dataset",               "config":"default", "split":"train",  "label":"ASOS Western"},
    {"id":3,  "hf":"Codatta/Fashion-1K",                           "config":"default", "split":"train",  "label":"Codatta VTON Refs"},
    {"id":4,  "hf":"prithivMLmods/Shoe-Net-10K",                   "config":"default", "split":"train",  "label":"Shoe-Net 10K"},
    {"id":5,  "hf":"keremberke/shoe-classification",               "config":"full",    "split":"train",  "label":"Shoe Classification"},
    {"id":6,  "hf":"ceyda/fashion-products-small",                 "config":"default", "split":"train",  "label":"Fashion Products 512px"},
    {"id":7,  "hf":"TheFatBallerina/flipkart-data-indian",         "config":"default", "split":"train",  "label":"Flipkart India"},
    {"id":8,  "hf":"akshatmehta98/Flipkart-Dataset",               "config":"default", "split":"train",  "label":"Flipkart Dataset"},
    {"id":9,  "hf":"detection-datasets/fashionpedia",              "config":"default", "split":"train",  "label":"Fashionpedia 46-cat"},
    {"id":10, "hf":"Fashion-Intelligence/ST-Net-dataset",          "config":"default", "split":"train",  "label":"ST-Net Clothing Pairs"},
    {"id":11, "hf":"pixta-ai/e-commerce-apparel-dataset-for-ai-ml","config":"default", "split":"train",  "label":"PIXTA Apparel"},
]


def hf_headers():
    h = {"Accept": "application/json"}
    if HF_TOKEN:
        h["Authorization"] = f"Bearer {HF_TOKEN}"
    return h


def fetch_sample_rows(hf: str, config: str, split: str, n: int = 3):
    url = f"{HF_API}/rows"
    params = {"dataset": hf, "config": config, "split": split, "offset": 0, "length": n}
    try:
        resp = httpx.get(url, params=params, headers=hf_headers(), timeout=30)
        if resp.status_code == 200:
            data = resp.json()
            return [r["row"] for r in data.get("rows", [])], data.get("features", {})
        elif resp.status_code == 404:
            return None, None
        else:
            return [], {}
    except Exception as exc:
        return [], {"error": str(exc)}


def fetch_dataset_info(hf: str, config: str):
    url = f"{HF_API}/info"
    try:
        resp = httpx.get(url, params={"dataset": hf, "config": config},
                         headers=hf_headers(), timeout=20)
        if resp.status_code == 200:
            return resp.json()
    except Exception:
        pass
    return {}


def check_image_in_row(row: dict, check_images: bool) -> str:
    """Return ✓/✗/? for image availability."""
    img_field = row.get("image") or row.get("img") or row.get("image_url") or row.get("img_link")
    if img_field is None:
        return "✗ NO IMAGE FIELD"
    if isinstance(img_field, dict):
        if img_field.get("bytes"):
            try:
                b = base64.b64decode(img_field["bytes"])
                return f"✓ base64 ({len(b)//1024}KB)"
            except Exception:
                return "? base64 decode failed"
        if img_field.get("url"):
            if not check_images:
                return f"✓ URL: {img_field['url'][:50]}..."
            try:
                r = httpx.head(img_field["url"], timeout=10, follow_redirects=True)
                return f"{'✓' if r.status_code==200 else '✗'} URL ({r.status_code})"
            except Exception as e:
                return f"✗ URL unreachable: {e}"
    if isinstance(img_field, str) and img_field.startswith("http"):
        if not check_images:
            return f"✓ URL str: {img_field[:50]}..."
        try:
            r = httpx.head(img_field, timeout=10, follow_redirects=True)
            return f"{'✓' if r.status_code==200 else '✗'} ({r.status_code})"
        except Exception:
            return "✗ URL unreachable"
    return f"? unknown type: {type(img_field).__name__}"


def preview_dataset(ds: dict, check_images: bool):
    print(f"\n{'='*70}")
    print(f"  DS #{ds['id']:2d}: {ds['label']}")
    print(f"  HF:     {ds['hf']}")
    print(f"  Config: {ds['config']} / Split: {ds['split']}")
    print(f"{'='*70}")

    rows, features = fetch_sample_rows(ds["hf"], ds["config"], ds["split"])

    if rows is None:
        print("  ✗ NOT ACCESSIBLE — dataset not found or requires auth")
        print("    → This dataset will be SKIPPED during seeding")
        return {"id": ds["id"], "status": "not_accessible"}

    if not rows:
        print("  ✗ EMPTY — no rows returned")
        return {"id": ds["id"], "status": "empty"}

    # Column list
    columns = list(rows[0].keys()) if rows else []
    print(f"\n  Columns ({len(columns)}):")
    for col in columns:
        val = rows[0].get(col)
        t = type(val).__name__ if val is not None else "null"
        if isinstance(val, dict):
            sub_keys = list(val.keys())[:4]
            t = f"dict({', '.join(sub_keys)})"
        elif isinstance(val, list):
            t = f"list[{len(val)}]"
        elif isinstance(val, str) and len(val) > 60:
            val = val[:57] + "..."
        print(f"    {col:30s} {t:20s}  = {repr(val)[:60] if not isinstance(val, dict) else ''}")

    # Image check
    print(f"\n  Image availability (row 0):")
    img_status = check_image_in_row(rows[0], check_images)
    print(f"    {img_status}")

    # Sample rows summary
    print(f"\n  Sample rows ({len(rows)}):")
    for i, row in enumerate(rows):
        # extract key fields for display
        name  = (row.get("productDisplayName") or row.get("title") or
                 row.get("product_name") or row.get("name") or "N/A")
        cat   = (row.get("masterCategory") or row.get("category") or
                 row.get("label") or "N/A")
        brand = row.get("brand") or row.get("brandName") or "N/A"
        print(f"    [{i}] {str(name)[:45]:45s} | cat={str(cat)[:20]:20s} | brand={str(brand)[:15]}")

    # Category coverage if available
    cat_field = None
    for f in ["masterCategory", "category", "label", "class_label"]:
        if f in columns:
            cat_field = f
            break
    if cat_field:
        cats = set(str(r.get(cat_field, "")) for r in rows if r.get(cat_field))
        print(f"\n  Categories seen in sample: {cats}")

    print(f"\n  STATUS: ✓ ACCESSIBLE — safe to include in seed")
    return {"id": ds["id"], "status": "ok", "columns": columns, "sample_count": len(rows)}


def main():
    parser = argparse.ArgumentParser(description="Preview HuggingFace datasets before seeding")
    parser.add_argument("--id",           type=str, default="all", help="Dataset IDs to preview (e.g. 1,2,3)")
    parser.add_argument("--check-images", action="store_true",     help="Actually fetch one image per dataset (slower)")
    args = parser.parse_args()

    if args.id == "all":
        ids_to_preview = [ds["id"] for ds in DATASETS]
    else:
        ids_to_preview = [int(x.strip()) for x in args.id.split(",")]

    results = []
    for ds in DATASETS:
        if ds["id"] not in ids_to_preview:
            continue
        result = preview_dataset(ds, args.check_images)
        results.append(result)

    print(f"\n\n{'='*70}")
    print("PREVIEW SUMMARY")
    print(f"{'='*70}")
    accessible = [r for r in results if r["status"] == "ok"]
    blocked    = [r for r in results if r["status"] != "ok"]

    for r in accessible:
        ds = next(d for d in DATASETS if d["id"] == r["id"])
        print(f"  ✓ #{r['id']:2d} {ds['label']}")
    for r in blocked:
        ds = next(d for d in DATASETS if d["id"] == r["id"])
        print(f"  ✗ #{r['id']:2d} {ds['label']} — {r['status']}")

    print(f"\n{len(accessible)}/{len(results)} datasets accessible")
    print(f"\nRun the seeder:\n  python scripts/multi_source_seed.py --limit 500  (quick test)")
    print(f"  python scripts/multi_source_seed.py              (full seed)")

    if blocked:
        blocked_ids = ",".join(str(r["id"]) for r in accessible)
        print(f"\nSeed only accessible ones:\n  python scripts/multi_source_seed.py --sources {blocked_ids}")


if __name__ == "__main__":
    main()
