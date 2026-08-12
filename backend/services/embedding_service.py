"""
Embedding Service.
Adds semantic product search and outfit-compatibility scoring — the
catalog previously only supported exact keyword/category filters
(Postgres tsvector), which can't answer "find something like this but
cheaper" or "does this top actually go with this skirt."

Uses a free, open-source sentence-transformer model (all-MiniLM-L6-v2,
~80MB, runs on CPU, no API cost) to embed product text (name + brand +
color + category) into vectors, stored in Supabase's pgvector extension.
Falls back gracefully to keyword search if pgvector isn't enabled.
"""
import asyncio
import logging
from typing import Optional

from utils.supabase_client import get_client

logger = logging.getLogger(__name__)

_model = None
EMBEDDING_DIM = 384   # all-MiniLM-L6-v2 output dimension


def _get_model():
    """Lazy-load sentence-transformers model — avoids slow import on cold start."""
    global _model
    if _model is None:
        try:
            from sentence_transformers import SentenceTransformer
            _model = SentenceTransformer("all-MiniLM-L6-v2")
            logger.info("Loaded sentence-transformers embedding model")
        except ImportError:
            logger.warning(
                "sentence-transformers not installed — semantic search disabled. "
                "Run: pip install sentence-transformers"
            )
            _model = False
    return _model


def _product_text(p: dict) -> str:
    """Build the text representation used for embedding a product."""
    parts = [p.get("name", ""), p.get("brand", "") or "", p.get("color", "") or "",
             p.get("sub_category", "") or "", p.get("fabric_type", "") or ""]
    return " ".join(str(x) for x in parts if x).strip()


async def embed_product(product: dict) -> Optional[list[float]]:
    """Generate embedding vector for a single product."""
    model = _get_model()
    if model is False:
        return None
    text = _product_text(product)
    if not text:
        return None
    vec = await asyncio.to_thread(model.encode, text)
    return vec.tolist()


async def backfill_embeddings(batch_size: int = 100, max_products: Optional[int] = None) -> int:
    """
    One-time / periodic job: compute embeddings for all products missing one.
    Run after seeding (scripts/multi_source_seed.py) to enable semantic search.

    Usage: python -c "import asyncio; from services.embedding_service import backfill_embeddings; asyncio.run(backfill_embeddings())"
    """
    model = _get_model()
    if model is False:
        logger.error("Cannot backfill — sentence-transformers not installed")
        return 0

    client = get_client()
    processed = 0
    offset = 0

    while True:
        query = client.table("products").select("id,name,brand,color,sub_category,fabric_type").is_("embedding", "null")
        result = query.range(offset, offset + batch_size - 1).execute()
        rows = result.data or []
        if not rows:
            break

        texts = [_product_text(r) for r in rows]
        vectors = await asyncio.to_thread(model.encode, texts)

        for row, vec in zip(rows, vectors):
            try:
                client.table("products").update({"embedding": vec.tolist()}).eq("id", row["id"]).execute()
                processed += 1
            except Exception as exc:
                logger.warning(f"Embedding update failed for {row['id']}: {exc}")

        logger.info(f"Embedded {processed} products so far...")
        offset += batch_size

        if max_products and processed >= max_products:
            break

    logger.info(f"Backfill complete: {processed} products embedded")
    return processed


async def semantic_search(query: str, category: Optional[str] = None, limit: int = 20) -> list[dict]:
    """
    Search products by semantic meaning rather than exact keyword match.
    Falls back to keyword search if embeddings aren't available.
    """
    model = _get_model()
    if model is False:
        from services.catalog_service import search_products
        result = search_products(query, page=1, limit=limit)
        return result.get("products", [])

    query_vec = await asyncio.to_thread(model.encode, query)
    client = get_client()

    try:
        # pgvector cosine similarity search via Supabase RPC function
        # (requires the match_products SQL function — see migrations/002_embeddings.sql)
        params = {"query_embedding": query_vec.tolist(), "match_count": limit}
        if category:
            params["filter_category"] = category
        result = client.rpc("match_products", params).execute()
        return result.data or []
    except Exception as exc:
        logger.warning(f"pgvector search failed ({exc}), falling back to keyword search")
        from services.catalog_service import search_products
        result = search_products(query, page=1, limit=limit)
        return result.get("products", [])


async def find_similar_products(product_id: str, category: Optional[str] = None, limit: int = 6) -> list[dict]:
    """
    Find products similar to a given product — used by the agentic stylist
    to build coordinated outfits ("find bottoms that match this top's vibe")
    and by the frontend for "you might also like" on product detail views.
    """
    client = get_client()

    try:
        source = client.table("products").select("embedding,category,name").eq("id", product_id).single().execute()
        if not source.data or not source.data.get("embedding"):
            return await _fallback_similar(product_id, category, limit)

        params = {
            "query_embedding": source.data["embedding"],
            "match_count": limit + 1,   # +1 since it'll match itself
        }
        if category:
            params["filter_category"] = category

        result = client.rpc("match_products", params).execute()
        products = [p for p in (result.data or []) if p.get("id") != product_id]
        return products[:limit]

    except Exception as exc:
        logger.warning(f"Similarity search failed ({exc}), using fallback")
        return await _fallback_similar(product_id, category, limit)


async def _fallback_similar(product_id: str, category: Optional[str], limit: int) -> list[dict]:
    """No-embedding fallback: same category/brand, different product."""
    client = get_client()
    try:
        source = client.table("products").select("category,brand,color").eq("id", product_id).single().execute()
        if not source.data:
            return []
        query = client.table("products").select("*").eq("category", category or source.data["category"]).neq("id", product_id).limit(limit)
        result = query.execute()
        return result.data or []
    except Exception:
        return []


async def outfit_compatibility_score(product_ids: list[str]) -> dict:
    """
    Score how well a set of products work together as an outfit, using
    embedding similarity as a proxy for stylistic coherence (items with
    embeddings closer in vector space tend to share color/style language).

    Returns a 0-100 score + per-pair breakdown. This is a heuristic, not
    a fashion-trained compatibility model — flagged honestly as such in
    the response so the frontend can present it appropriately.
    """
    client = get_client()
    try:
        rows = client.table("products").select("id,name,embedding").in_("id", product_ids).execute().data or []
        vectors = {r["id"]: r["embedding"] for r in rows if r.get("embedding")}

        if len(vectors) < 2:
            return {"score": None, "note": "Not enough embedded products to score compatibility", "pairs": []}

        import numpy as np
        ids = list(vectors.keys())
        pairs = []
        similarities = []

        for i in range(len(ids)):
            for j in range(i + 1, len(ids)):
                v1, v2 = np.array(vectors[ids[i]]), np.array(vectors[ids[j]])
                cos_sim = float(np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2) + 1e-8))
                similarities.append(cos_sim)
                pairs.append({"a": ids[i], "b": ids[j], "similarity": round(cos_sim, 3)})

        avg_sim = sum(similarities) / len(similarities)
        # map cosine similarity (~0.2-0.8 typical range for fashion text embeddings)
        # to a friendlier 0-100 "coherence" score
        score = max(0, min(100, int((avg_sim - 0.1) / 0.6 * 100)))

        return {
            "score": score,
            "note": "Heuristic score based on text-embedding similarity — indicates thematic/stylistic overlap, not a trained fashion-compatibility model.",
            "pairs": pairs,
        }
    except Exception as exc:
        logger.error(f"Compatibility scoring failed: {exc}")
        return {"score": None, "note": f"Scoring unavailable: {exc}", "pairs": []}
