"""
upload_pose_refs.py
Uploads 5 reference pose images to Supabase Storage.
These are used by IDM-VTON for multi-angle try-on generation.

Pose images should be:
- Clear full-body human images in T-pose or neutral standing pose
- White/neutral background
- 768×1024 resolution
- PNG or JPEG

Usage:
  python scripts/upload_pose_refs.py --poses-dir ./assets/poses/
"""
import argparse
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_KEY = os.environ["SUPABASE_SERVICE_KEY"]
BUCKET       = "poshaaq-assets"

# Expected pose filenames
REQUIRED_POSES = ["front.jpg", "back.jpg", "left.jpg", "right.jpg", "closeup.jpg"]


def upload_poses(poses_dir: str):
    client = create_client(SUPABASE_URL, SUPABASE_KEY)
    poses_path = Path(poses_dir)

    if not poses_path.exists():
        print(f"Error: poses directory not found: {poses_dir}")
        sys.exit(1)

    uploaded = []
    missing  = []

    for pose_file in REQUIRED_POSES:
        file_path = poses_path / pose_file
        if not file_path.exists():
            # try PNG
            file_path = poses_path / pose_file.replace(".jpg", ".png")

        if not file_path.exists():
            print(f"  MISSING: {pose_file}")
            missing.append(pose_file)
            continue

        print(f"  Uploading: {pose_file}...", end="")

        data = file_path.read_bytes()
        storage_path = f"poses/{pose_file}"
        content_type = "image/jpeg" if file_path.suffix == ".jpg" else "image/png"

        client.storage.from_(BUCKET).upload(
            path=storage_path,
            file=data,
            file_options={"content-type": content_type, "upsert": "true"},
        )

        url = client.storage.from_(BUCKET).get_public_url(storage_path)
        print(f" ✓ {url}")
        uploaded.append({"pose": pose_file.replace(".jpg", "").replace(".png", ""), "url": url})

    print(f"\nUploaded: {len(uploaded)} | Missing: {len(missing)}")

    if missing:
        print(f"\nMissing poses: {missing}")
        print("Download suitable pose reference images and place them in the poses directory.")
        print("Sources: Unsplash, Pexels (search 'person white background standing')")

    if uploaded:
        print("\nAdd these URLs to your .env or use them directly in chain_tryon.py POSE_REF_URLS:")
        for item in uploaded:
            print(f'  "{item["pose"]}": "{item["url"]}",')


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Upload pose reference images to Supabase")
    parser.add_argument("--poses-dir", default="./assets/poses/", help="Directory containing pose images")
    args = parser.parse_args()
    upload_poses(args.poses_dir)
