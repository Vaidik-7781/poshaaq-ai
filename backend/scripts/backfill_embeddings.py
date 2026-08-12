"""
backfill_embeddings.py
Run this AFTER seeding products (multi_source_seed.py) and AFTER applying
migrations/002_embeddings.sql, to compute semantic embeddings for every
product. Enables /stylist/search/semantic, find_similar_products, and
outfit compatibility scoring.

Usage:
  python scripts/backfill_embeddings.py                # all products
  python scripts/backfill_embeddings.py --max 5000      # first 5000 only (test)
"""
import argparse
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from services.embedding_service import backfill_embeddings


async def main():
    parser = argparse.ArgumentParser(description="Backfill product embeddings for semantic search")
    parser.add_argument("--max", type=int, default=None, help="Max products to process (default: all)")
    parser.add_argument("--batch-size", type=int, default=100)
    args = parser.parse_args()

    print("Starting embedding backfill...")
    print("(Requires: pip install sentence-transformers, and migrations/002_embeddings.sql applied)")
    print()

    count = await backfill_embeddings(batch_size=args.batch_size, max_products=args.max)

    print(f"\nDone. {count} products embedded.")
    print("Semantic search is now live at GET /stylist/search/semantic?q=...")


if __name__ == "__main__":
    asyncio.run(main())
