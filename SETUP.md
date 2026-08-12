# POSHAAQ.AI — Complete Project

AI-powered virtual fashion try-on platform. Full-stack: FastAPI backend + Next.js 14 frontend.

```
poshaaq/
├── backend/     ← FastAPI, Python 3.11+
└── frontend/    ← Next.js 14, TypeScript
```

---

## What's actually verified vs. what needs your confirmation

Being direct about this: every file in this project has been syntax-checked,
every backend route has been cross-referenced against every frontend API
call, every import has been traced to a real function, and one real bug
(a missing closing brace that would have broken the onboarding page build)
was found and fixed during a full audit pass. That part is done.

**What has NOT been run end-to-end**, because it requires real credentials
and real infrastructure this environment doesn't have:

1. **The actual `npm install && npm run dev`** — TypeScript's compiler can
   catch type errors that a bracket-balance check cannot. Run this first.
2. **The actual try-on quality** — `test_idm_vton_quality.py` in the backend
   needs to be run against real photos with your own eyes on the output.
3. **A real Supabase database** — schema.sql + both migration files need to
   actually run against a live Postgres instance.
4. **Real Clerk keys** — auth flow needs real `pk_test_...` / `sk_test_...`
   keys to actually test sign-in/sign-up/protected routes.

This is not hedging — it's the honest boundary of what can be verified
without live infrastructure. Follow the steps below in order and each
of these gets confirmed within the first hour of setup.

---

## Setup — do this in order

### 1. Backend first

```bash
cd backend
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Fill in `.env`:
- `SUPABASE_URL` + `SUPABASE_SERVICE_KEY` — create a free project at supabase.com
- `HF_TOKEN` — free at huggingface.co/settings/tokens
- `GROQ_API_KEY` — free at console.groq.com
- Everything else can stay blank for local dev (features degrade gracefully)

### 2. Database schema

In the Supabase SQL Editor, run in this exact order:
1. `backend/schema.sql`
2. `backend/migrations/001_initial.sql`
3. `backend/migrations/002_embeddings.sql`

Then in Supabase Dashboard → Storage, create a bucket named `poshaaq-assets`,
set it to **Public**.

### 3. Seed real product data

```bash
cd backend
python scripts/preview_datasets.py               # confirms all 11 sources reachable
python scripts/multi_source_seed.py --limit 500   # quick test seed (~5,500 products)
python scripts/verify_seed.py                     # confirms images actually resolve
```

If that looks right, run the full seed (~120k products, takes a while):
```bash
python scripts/multi_source_seed.py
python scripts/backfill_embeddings.py             # enables semantic search
```

### 4. Run the backend

```bash
uvicorn main:app --reload --port 8000
```

Visit `http://localhost:8000/docs` — you should see every endpoint listed.
Visit `http://localhost:8000/health` — confirm `"supabase": "ok"` and
`"huggingface": "token_set"`.

### 5. Frontend

```bash
cd frontend
npm install
cp .env.example .env.local
```

Fill in `.env.local`:
- `NEXT_PUBLIC_BACKEND_URL=http://localhost:8000`
- `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY` + `CLERK_SECRET_KEY` — free at clerk.com,
  create a new application, copy both keys

```bash
npm run dev
```

Visit `http://localhost:3000`. This is the point where `npm run dev`'s own
TypeScript checking will surface anything the manual audit couldn't catch —
if it compiles clean and the homepage loads, the frontend build itself is sound.

### 6. Confirm the core loop works

1. Sign up on `/auth/signup`
2. Go through `/onboarding` — upload a real photo, accept consent, set measurements
3. Land on `/tryon` — select a garment from the (now-seeded) catalog
4. Click generate — watch the real progress bar (job-queue polling, not a blocking spinner)
5. **Look at the actual result image.** This is the moment that answers whether
   the core product premise works. If it looks good, you're in great shape.
   If it doesn't, that's real information — not a bug in this code, but a
   signal about the underlying IDM-VTON model's quality for your use case.

---

## What's genuinely new since the last handoff (this session's audit)

- **Fixed:** onboarding page had a missing closing brace — would have failed
  the Next.js build entirely. Found via a full bracket-balance sweep of every
  `.tsx` file in the project.
- **Fixed:** `middleware.ts` was using `authMiddleware`, an API removed in
  Clerk v5 (which is what `package.json` actually specifies). Replaced with
  the correct v5 `clerkMiddleware` + `createRouteMatcher` pattern. This would
  have crashed on first request to any protected route.
- **Fixed:** `/privacy` and `/terms` were missing from the middleware's public
  routes list — they'd have redirected to login even though they're meant to
  be publicly readable.
- **Fixed:** `ADMIN_API_KEY`, `CLERK_WEBHOOK_SECRET`, and `svix` (needed for
  real webhook signature verification) were used in code but missing from
  `.env.example` and `requirements.txt` respectively.
- **Verified:** every one of the ~35 frontend API calls in `lib/api.ts` and
  the raw `fetch()` calls in the hooks were cross-checked byte-for-byte
  against the actual FastAPI route decorators — all match.
- **Verified:** every router imported in `main.py` resolves to a real file;
  every service function called by a router exists with matching signatures.

## Known limitations, stated plainly

- The 3D avatar mesh is still a geometric placeholder (boxes, not a real
  body scan) unless the HuggingFace SMPL-X space integration in
  `smplx_service.py` proves reachable — it has a fallback specifically
  because that dependency was never confirmed live.
- Ethnic wear (saree/lehenga/sherwani) product density from the 11 seeded
  datasets will be thinner than Western wear — check `/products/stats`
  after seeding to see the real breakdown, no dataset used is an
  ethnic-wear specialist.
- Content moderation (`nudenet`) and quality scoring (Groq vision model)
  both degrade gracefully to "allow through" if their dependencies aren't
  installed or the API is unreachable — intentional, so a missing optional
  piece doesn't take down the core flow, but it means those safety nets
  are only as good as your confirming they're actually active in production.
