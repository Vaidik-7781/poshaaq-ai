-- ============================================================
-- POSHAAQ.AI — Supabase Schema
-- Run this in Supabase SQL Editor (Dashboard → SQL Editor)
-- ============================================================

-- ── Products ─────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS products (
    id              TEXT PRIMARY KEY DEFAULT gen_random_uuid()::text,
    name            TEXT NOT NULL,
    brand           TEXT,
    category        TEXT NOT NULL,  -- topwear / bottomwear / footwear / accessory / ethnic
    sub_category    TEXT,           -- shirts / jeans / sneakers / saree / kurta ...
    gender          TEXT DEFAULT 'unisex',
    price           NUMERIC(10,2),
    original_price  NUMERIC(10,2),
    color           TEXT,
    fabric_type     TEXT,
    image_url       TEXT NOT NULL,
    source_url      TEXT,           -- original product page URL
    dataset_source  TEXT,           -- 'kaggle_fashion' | 'myntra_affiliate' | 'amazon_pa'
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_products_category    ON products (category);
CREATE INDEX idx_products_sub_cat     ON products (sub_category);
CREATE INDEX idx_products_brand       ON products (brand);
CREATE INDEX idx_products_gender      ON products (gender);
CREATE INDEX IF NOT EXISTS idx_products_dataset_source ON products (dataset_source);
CREATE INDEX IF NOT EXISTS idx_products_cat_gender ON products (category, gender);

-- Full-text search on name + brand
ALTER TABLE products ADD COLUMN IF NOT EXISTS fts tsvector
    GENERATED ALWAYS AS (to_tsvector('english', name || ' ' || COALESCE(brand, ''))) STORED;
CREATE INDEX idx_products_fts ON products USING GIN (fts);


-- ── Avatars ───────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS avatars (
    id               TEXT PRIMARY KEY DEFAULT gen_random_uuid()::text,
    user_id          TEXT NOT NULL,
    mesh_url         TEXT,           -- .obj file in Supabase Storage
    preview_image_url TEXT,
    measurements     JSONB,          -- {height_cm, chest_cm, waist_cm, hip_cm, ...}
    skin_tone        TEXT,           -- hex color
    created_at       TIMESTAMPTZ DEFAULT NOW(),
    updated_at       TIMESTAMPTZ DEFAULT NOW()
);

CREATE UNIQUE INDEX idx_avatars_user ON avatars (user_id);


-- ── Try-on sessions ───────────────────────────────────────────
CREATE TABLE IF NOT EXISTS tryon_sessions (
    id               TEXT PRIMARY KEY DEFAULT gen_random_uuid()::text,
    user_id          TEXT,
    outfit_items     JSONB,          -- [{garment_url, category, product_id}]
    result_image_url TEXT NOT NULL,
    pose             TEXT DEFAULT 'front',
    created_at       TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_tryon_user ON tryon_sessions (user_id);
CREATE INDEX idx_tryon_created ON tryon_sessions (created_at DESC);


-- ── Try-on cache ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS tryon_cache (
    cache_key    TEXT PRIMARY KEY,
    result_url   TEXT NOT NULL,
    hit_count    INT DEFAULT 0,
    created_at   TIMESTAMPTZ DEFAULT NOW()
);


-- ── Saved outfits ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS outfits (
    id               TEXT PRIMARY KEY DEFAULT gen_random_uuid()::text,
    user_id          TEXT NOT NULL,
    name             TEXT,
    items            JSONB NOT NULL, -- [{product_id, garment_url, category}]
    preview_image_url TEXT,
    occasion         TEXT,           -- college / date / wedding / gym / ethnic
    total_price      NUMERIC(10,2),
    is_public        BOOLEAN DEFAULT FALSE,
    likes            INT DEFAULT 0,
    created_at       TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_outfits_user    ON outfits (user_id);
CREATE INDEX idx_outfits_public  ON outfits (is_public) WHERE is_public = TRUE;
CREATE INDEX idx_outfits_likes   ON outfits (likes DESC);


-- ── Wardrobe items (user's own clothes) ───────────────────────
CREATE TABLE IF NOT EXISTS wardrobe_items (
    id           TEXT PRIMARY KEY DEFAULT gen_random_uuid()::text,
    user_id      TEXT NOT NULL,
    image_url    TEXT NOT NULL,       -- bg-removed image in Supabase Storage
    category     TEXT,
    color        TEXT,
    brand        TEXT,
    notes        TEXT,
    created_at   TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_wardrobe_user ON wardrobe_items (user_id);


-- ── Size history ──────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS size_history (
    id           TEXT PRIMARY KEY DEFAULT gen_random_uuid()::text,
    user_id      TEXT NOT NULL,
    brand        TEXT NOT NULL,
    category     TEXT NOT NULL,
    size_worn    TEXT NOT NULL,
    fit_feedback TEXT,               -- 'perfect' | 'too_small' | 'too_large'
    created_at   TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_size_user_brand ON size_history (user_id, brand);


-- ── Supabase Storage buckets ──────────────────────────────────
-- Run in Supabase Dashboard → Storage → New bucket
-- Bucket name: poshaaq-assets
-- Public: YES (so images are accessible without auth tokens)
-- Folder structure inside:
--   tryons/           ← generated try-on results
--   tryons/poses/     ← multi-angle results
--   garments/clean/   ← bg-removed garment images
--   avatars/          ← avatar previews
--   meshes/           ← .obj 3D mesh files
--   backgrounds/      ← bg-removed person images
--   ethnic/           ← ethnic base layer images
--   ethnic/clean/     ← bg-removed ethnic garments
--   poses/            ← reference pose images (front/back/left/right/closeup)

-- ── RLS policies (keep data private) ─────────────────────────
-- Enable RLS on all user tables
ALTER TABLE avatars        ENABLE ROW LEVEL SECURITY;
ALTER TABLE tryon_sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE outfits        ENABLE ROW LEVEL SECURITY;
ALTER TABLE wardrobe_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE size_history   ENABLE ROW LEVEL SECURITY;

-- Service role bypasses RLS (backend uses service key — safe)
-- Anon/authenticated users can only see their own data
CREATE POLICY "users_own_data" ON avatars
    FOR ALL USING (user_id = auth.uid()::text);

CREATE POLICY "users_own_sessions" ON tryon_sessions
    FOR ALL USING (user_id = auth.uid()::text);

CREATE POLICY "users_own_outfits" ON outfits
    FOR SELECT USING (user_id = auth.uid()::text OR is_public = TRUE);

CREATE POLICY "users_insert_outfits" ON outfits
    FOR INSERT WITH CHECK (user_id = auth.uid()::text);

CREATE POLICY "users_update_outfits" ON outfits
    FOR UPDATE USING (user_id = auth.uid()::text);

CREATE POLICY "users_delete_outfits" ON outfits
    FOR DELETE USING (user_id = auth.uid()::text);

CREATE POLICY "users_own_wardrobe" ON wardrobe_items
    FOR ALL USING (user_id = auth.uid()::text);

CREATE POLICY "users_own_sizes" ON size_history
    FOR ALL USING (user_id = auth.uid()::text);

-- Products are public read
CREATE POLICY "products_public_read" ON products
    FOR SELECT USING (TRUE);

-- ── User profiles ─────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS user_profiles (
    user_id          TEXT PRIMARY KEY,
    name             TEXT,
    email            TEXT,
    gender           TEXT DEFAULT 'male',
    height_cm        NUMERIC(5,1),
    weight_kg        NUMERIC(5,1),
    chest_cm         NUMERIC(5,1),
    waist_cm         NUMERIC(5,1),
    hip_cm           NUMERIC(5,1),
    shoulder_cm      NUMERIC(5,1),
    inseam_cm        NUMERIC(5,1),
    skin_tone        TEXT,
    preferred_brands TEXT[],
    preferred_colors TEXT[],
    city             TEXT,
    created_at       TIMESTAMPTZ DEFAULT NOW(),
    updated_at       TIMESTAMPTZ DEFAULT NOW()
);

ALTER TABLE user_profiles ENABLE ROW LEVEL SECURITY;
CREATE POLICY "users_own_profile" ON user_profiles
    FOR ALL USING (user_id = auth.uid()::text);

-- wardrobe_items needs clean_image_url column
ALTER TABLE wardrobe_items ADD COLUMN IF NOT EXISTS clean_image_url TEXT;
