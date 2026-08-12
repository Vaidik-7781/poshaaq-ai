"""
upload_ethnic_bases.py
Uploads ethnic wear base layer images to Supabase Storage.

These neutral-color base images are used as intermediate layers
in the ethnic try-on pipeline when the user doesn't provide them:
  - base_blouse.png    → used under sarees/lehengas
  - base_petticoat.png → used under sarees
  - base_churidar.png  → used under sherwanis/salwars

Requirements for base images:
  - White or off-white colored garment
  - Flat lay or model image on white background
  - 768×1024 resolution PNG preferred
  - No logos or branding

Usage:
  python scripts/upload_ethnic_bases.py --bases-dir ./assets/ethnic/
"""
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_KEY = os.environ["SUPABASE_SERVICE_KEY"]
BUCKET       = "poshaaq-assets"

REQUIRED_BASES = {
    "base_blouse.png":    "Plain white/cream fitted blouse (saree/lehenga inner top)",
    "base_petticoat.png": "Plain white petticoat/underskirt (saree inner layer)",
    "base_churidar.png":  "Plain white/cream churidar trousers (sherwani/salwar inner)",
}


def upload_bases(bases_dir: str):
    client = create_client(SUPABASE_URL, SUPABASE_KEY)
    base_path = Path(bases_dir)

    if not base_path.exists():
        print(f"Error: directory not found: {bases_dir}")
        sys.exit(1)

    for filename, description in REQUIRED_BASES.items():
        file_path = base_path / filename
        if not file_path.exists():
            print(f"  MISSING: {filename} — {description}")
            continue

        print(f"  Uploading: {filename}...", end="")

        data         = file_path.read_bytes()
        storage_path = f"ethnic/{filename}"

        client.storage.from_(BUCKET).upload(
            path=storage_path,
            file=data,
            file_options={"content-type": "image/png", "upsert": "true"},
        )

        url = client.storage.from_(BUCKET).get_public_url(storage_path)
        print(f" ✓")
        print(f"    URL: {url}")

    print("\nUpdate BASE_BLOUSE_URL, BASE_PETTICOAT_URL, BASE_CHURIDAR_URL in routers/ethnic.py")
    print("Replace {SUPABASE_URL} placeholder with your actual Supabase project URL")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Upload ethnic base layer images")
    parser.add_argument("--bases-dir", default="./assets/ethnic/", help="Directory with base images")
    args = parser.parse_args()
    upload_bases(args.bases_dir)
