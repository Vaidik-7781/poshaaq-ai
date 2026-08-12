-- ============================================================
-- Migration 002 — pgvector embeddings for semantic product search
-- Enables: semantic_search(), find_similar_products(), outfit
-- compatibility scoring in services/embedding_service.py
-- ============================================================

-- Enable pgvector extension (Supabase has this pre-installed, just needs enabling)
CREATE EXTENSION IF NOT EXISTS vector;

-- Add embedding column to products (384-dim for all-MiniLM-L6-v2)
ALTER TABLE products ADD COLUMN IF NOT EXISTS embedding vector(384);

-- Index for fast approximate nearest-neighbor search
CREATE INDEX IF NOT EXISTS idx_products_embedding
    ON products USING ivfflat (embedding vector_cosine_ops)
    WITH (lists = 100);

-- RPC function for cosine similarity search, callable via Supabase client.rpc()
CREATE OR REPLACE FUNCTION match_products(
    query_embedding vector(384),
    match_count int DEFAULT 10,
    filter_category text DEFAULT NULL
)
RETURNS TABLE (
    id text,
    name text,
    brand text,
    category text,
    sub_category text,
    price numeric,
    color text,
    image_url text,
    similarity float
)
LANGUAGE plpgsql
AS $$
BEGIN
    RETURN QUERY
    SELECT
        p.id, p.name, p.brand, p.category, p.sub_category,
        p.price, p.color, p.image_url,
        1 - (p.embedding <=> query_embedding) AS similarity
    FROM products p
    WHERE p.embedding IS NOT NULL
      AND (filter_category IS NULL OR p.category = filter_category)
    ORDER BY p.embedding <=> query_embedding
    LIMIT match_count;
END;
$$;

INSERT INTO schema_migrations (version) VALUES ('002_embeddings')
ON CONFLICT (version) DO NOTHING;

-- ── Note ──────────────────────────────────────────────────────
-- After running this migration and seeding products, run the backfill:
--   python -c "import asyncio; from services.embedding_service import backfill_embeddings; asyncio.run(backfill_embeddings())"
-- This computes embeddings for every product missing one. Takes a few
-- minutes for 10k+ products on CPU. Re-run anytime after seeding new
-- products — it only processes rows where embedding IS NULL.
