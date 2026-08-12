-- ============================================================
-- Migration 001 — Initial schema + consent/jobs additions
-- Run this AFTER schema.sql (or merge — this is the delta
-- needed for job_queue, consent_service, and admin features)
-- ============================================================

-- ── Consent log ───────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS consent_log (
    id               TEXT PRIMARY KEY DEFAULT gen_random_uuid()::text,
    user_id          TEXT NOT NULL,
    photo_url        TEXT NOT NULL,
    consent_version  TEXT DEFAULT 'v1',
    consented_at     TIMESTAMPTZ DEFAULT NOW(),
    deleted_at       TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS idx_consent_user        ON consent_log (user_id);
CREATE INDEX IF NOT EXISTS idx_consent_active       ON consent_log (user_id) WHERE deleted_at IS NULL;
CREATE INDEX IF NOT EXISTS idx_consent_consented_at ON consent_log (consented_at);

ALTER TABLE consent_log ENABLE ROW LEVEL SECURITY;
CREATE POLICY "users_own_consent" ON consent_log
    FOR ALL USING (user_id = auth.uid()::text);


-- ── Job status (async job queue) ─────────────────────────────
CREATE TABLE IF NOT EXISTS job_status (
    id           TEXT PRIMARY KEY DEFAULT gen_random_uuid()::text,
    user_id      TEXT,
    job_type     TEXT NOT NULL,        -- 'tryon_single' | 'tryon_chain' | 'avatar_create' | 'multiview'
    status       TEXT NOT NULL DEFAULT 'queued',  -- queued | processing | done | failed
    input        JSONB,
    result       JSONB,
    error        TEXT,
    progress     INT DEFAULT 0,
    dismissed    BOOLEAN DEFAULT FALSE,
    created_at   TIMESTAMPTZ DEFAULT NOW(),
    updated_at   TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_job_user       ON job_status (user_id);
CREATE INDEX IF NOT EXISTS idx_job_status     ON job_status (status);
CREATE INDEX IF NOT EXISTS idx_job_created    ON job_status (created_at DESC);
CREATE INDEX IF NOT EXISTS idx_job_processing ON job_status (status, created_at) WHERE status = 'processing';

-- auto-update updated_at on change
CREATE OR REPLACE FUNCTION update_job_status_timestamp()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_job_status_updated ON job_status;
CREATE TRIGGER trg_job_status_updated
    BEFORE UPDATE ON job_status
    FOR EACH ROW
    EXECUTE FUNCTION update_job_status_timestamp();

ALTER TABLE job_status ENABLE ROW LEVEL SECURITY;
CREATE POLICY "users_own_jobs" ON job_status
    FOR SELECT USING (user_id = auth.uid()::text OR user_id IS NULL);


-- ── Avatars table addition: track source photo for retention logic ─────────
ALTER TABLE avatars ADD COLUMN IF NOT EXISTS source_photo_url TEXT;


-- ── Rate limit audit log (optional — useful for abuse investigation) ───────
CREATE TABLE IF NOT EXISTS rate_limit_log (
    id           TEXT PRIMARY KEY DEFAULT gen_random_uuid()::text,
    user_id      TEXT,
    endpoint     TEXT,
    blocked      BOOLEAN DEFAULT FALSE,
    created_at   TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_rate_limit_user ON rate_limit_log (user_id, created_at DESC);


-- ── Migration tracking ────────────────────────────────────────
CREATE TABLE IF NOT EXISTS schema_migrations (
    version      TEXT PRIMARY KEY,
    applied_at   TIMESTAMPTZ DEFAULT NOW()
);

INSERT INTO schema_migrations (version) VALUES ('001_initial')
ON CONFLICT (version) DO NOTHING;
