"""
IDM-VTON Quality Verification.

THIS IS THE MOST IMPORTANT SCRIPT IN THE REPO.

Before building anything else, before trusting the rest of the pipeline,
run this against 20+ real photo/garment combinations and LOOK AT THE
OUTPUT IMAGES YOURSELF. Automated assertions can only catch crashes —
they cannot tell you if a try-on result looks good, looks like garbage,
or looks subtly wrong (e.g. garment floating, wrong color, distorted body).

Usage:
    python tests/test_idm_vton_quality.py --photos-dir ./test_data/people \
                                            --garments-dir ./test_data/garments \
                                            --output-dir ./test_data/results

Then open ./test_data/results/ and manually grade each one:
  GOOD    — garment fits naturally, no major artifacts
  OK      — usable but visible issues (slight distortion, color shift)
  BAD     — unusable (garment missing, body distorted, wrong garment shape)

Record your pass rate. If <70% are GOOD/OK, the core product premise needs
a different approach (different model, paid API, or different garment
preprocessing) before continuing to build anything else.
"""
import argparse
import asyncio
import csv
import logging
import sys
import time
from itertools import product
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

# allow running as a script from repo root
sys.path.insert(0, str(Path(__file__).parent.parent))


async def run_quality_check(photos_dir: str, garments_dir: str, output_dir: str, max_pairs: int = 20):
    from services.idm_vton import run_tryon
    from utils.supabase_client import upload_image

    photos_path   = Path(photos_dir)
    garments_path = Path(garments_dir)
    output_path   = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    photo_files   = sorted([f for f in photos_path.glob("*") if f.suffix.lower() in (".jpg", ".jpeg", ".png")])
    garment_files = sorted([f for f in garments_path.glob("*") if f.suffix.lower() in (".jpg", ".jpeg", ".png")])

    if not photo_files:
        logger.error(f"No photos found in {photos_dir}. Add real test photos (full-body, varied poses/lighting).")
        return
    if not garment_files:
        logger.error(f"No garments found in {garments_dir}. Add real garment product images.")
        return

    logger.info(f"Found {len(photo_files)} photos, {len(garment_files)} garments")

    # upload local test files to get URLs the backend can fetch
    logger.info("Uploading test images to Supabase Storage...")
    photo_urls   = {f.name: upload_image(f.read_bytes(), folder="quality-test/photos", filename=f.name) for f in photo_files}
    garment_urls = {f.name: upload_image(f.read_bytes(), folder="quality-test/garments", filename=f.name) for f in garment_files}

    pairs = list(product(photo_files, garment_files))[:max_pairs]
    logger.info(f"Running {len(pairs)} photo×garment combinations...")

    results = []

    for i, (photo_file, garment_file) in enumerate(pairs, 1):
        pair_id = f"{photo_file.stem}_x_{garment_file.stem}"
        logger.info(f"[{i}/{len(pairs)}] {pair_id}")

        start = time.time()
        try:
            result_url = await run_tryon(
                person_image_url=photo_urls[photo_file.name],
                garment_image_url=garment_urls[garment_file.name],
                garment_description="clothing item",
            )
            elapsed = time.time() - start

            # download result locally for manual review
            import httpx
            resp = httpx.get(result_url, timeout=30)
            out_file = output_path / f"{pair_id}.png"
            out_file.write_bytes(resp.content)

            results.append({
                "pair_id": pair_id,
                "photo": photo_file.name,
                "garment": garment_file.name,
                "elapsed_seconds": round(elapsed, 1),
                "status": "completed",
                "result_file": str(out_file),
                "manual_grade": "",   # fill in after visual review
            })
            logger.info(f"  ✓ completed in {elapsed:.1f}s → {out_file}")

        except Exception as exc:
            elapsed = time.time() - start
            results.append({
                "pair_id": pair_id,
                "photo": photo_file.name,
                "garment": garment_file.name,
                "elapsed_seconds": round(elapsed, 1),
                "status": f"FAILED: {exc}",
                "result_file": "",
                "manual_grade": "BAD",
            })
            logger.error(f"  ✗ failed: {exc}")

    # write results CSV for manual grading
    csv_path = output_path / "quality_report.csv"
    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        writer.writeheader()
        writer.writerows(results)

    completed = sum(1 for r in results if r["status"] == "completed")
    failed    = len(results) - completed
    avg_time  = sum(r["elapsed_seconds"] for r in results if r["status"] == "completed") / max(completed, 1)

    print("\n" + "=" * 60)
    print("QUALITY CHECK SUMMARY")
    print("=" * 60)
    print(f"Total pairs tested:   {len(results)}")
    print(f"Completed (no crash): {completed}")
    print(f"Failed (crashed):     {failed}")
    print(f"Avg processing time:  {avg_time:.1f}s")
    print(f"\nResults saved to: {output_path}/")
    print(f"Report CSV:       {csv_path}")
    print("\n>>> NEXT STEP: open each image in", output_path, "and manually fill in")
    print(">>> the 'manual_grade' column (GOOD/OK/BAD) in quality_report.csv")
    print(">>> If GOOD+OK rate is below 70%, reconsider the try-on approach")
    print("=" * 60)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Verify IDM-VTON output quality with real images")
    parser.add_argument("--photos-dir",   required=True, help="Directory of real full-body person photos")
    parser.add_argument("--garments-dir", required=True, help="Directory of real garment product images")
    parser.add_argument("--output-dir",   default="./quality_test_results", help="Where to save results + report")
    parser.add_argument("--max-pairs",    type=int, default=20, help="Max photo×garment combinations to test")
    args = parser.parse_args()

    asyncio.run(run_quality_check(args.photos_dir, args.garments_dir, args.output_dir, args.max_pairs))
