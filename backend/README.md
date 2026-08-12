# POSHAAQ.AI — Backend

FastAPI backend for virtual fashion try-on, 3D avatar generation, ethnic wear simulation, and AI size recommendation.

---

## Stack

| Layer | Tool |
|---|---|
| Framework | FastAPI + Uvicorn |
| Try-On AI | IDM-VTON (HuggingFace Space) |
| Body Detection | MediaPipe Pose |
| 3D Mesh | SMPLify-X |
| BG Removal | rembg (U2Net) |
| Database | Supabase PostgreSQL |
| Storage | Supabase Storage |
| Deploy | Hugging Face Spaces (free GPU) |

---

## Setup

### 1. Clone and install

```bash
git clone https://github.com/yourname/poshaaq-backend
cd poshaaq-backend
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Environment variables

```bash
cp .env.example .env
# Fill in SUPABASE_URL, SUPABASE_SERVICE_KEY, HF_TOKEN
```

### 3. Supabase setup

1. Create project at supabase.com (free)
2. Create storage bucket `poshaaq-assets` (Public: ON)
3. Run `schema.sql` in Supabase SQL Editor

### 4. Seed product catalog (11 sources, ZERO downloads)

No Kaggle account, no local dataset files. Streams directly from 11 HuggingFace
datasets straight into Supabase via the `datasets-server` REST API.

```bash
# 1. Preview all 11 datasets first — confirms each is reachable and shows sample data
python scripts/preview_datasets.py

# 2. Quick test seed — 500 products per source (~5,500 total), fast sanity check
python scripts/multi_source_seed.py --limit 500

# 3. Verify the quick seed looks right
python scripts/verify_seed.py

# 4. Full seed — all 11 sources at full size (~120k+ products, takes a while)
python scripts/multi_source_seed.py

# Optional: seed only specific sources (see table below for IDs)
python scripts/multi_source_seed.py --sources 1,4,9 --limit 2000
```

**The 11 sources** (all public HuggingFace datasets, no auth required):

| ID | Dataset | Coverage |
|---|---|---|
| 1 | `ashraq/fashion-product-images-small` | Myntra India — all categories, men/women/boys/girls |
| 2 | `ivanleomk/asos-fashion-dataset` | ASOS — Western luxury/streetwear brands |
| 3 | `Codatta/Fashion-1K` | Garment reference images, built for VTON |
| 4 | `prithivMLmods/Shoe-Net-10K` | 10k footwear specialist |
| 5 | `keremberke/shoe-classification` | Shoe classification, clean studio images |
| 6 | `ceyda/fashion-products-small` | 512px Indian catalog (2nd source, dedup by hash) |
| 7 | `TheFatBallerina/flipkart-data-indian` | Flipkart India products |
| 8 | `akshatmehta98/Flipkart-Dataset` | Flipkart with descriptions |
| 9 | `detection-datasets/fashionpedia` | 46 fine-grained categories, strong on accessories |
| 10 | `Fashion-Intelligence/ST-Net-dataset` | Upper/lower clothing pairs |
| 11 | `pixta-ai/e-commerce-apparel-dataset-for-ai-ml` | E-commerce apparel |

All products dedupe automatically (md5 hash of `source:raw_id` as primary key) —
safe to re-run the seeder anytime, it upserts rather than duplicates.

Check `/products/stats` on the running backend anytime to see live counts per
category, gender, and source.

### 5. Run locally

```bash
uvicorn main:app --reload --port 8000
# Docs: http://localhost:8000/docs
```

---

## API Reference

### Try-On

| Method | Endpoint | Description |
|---|---|---|
| POST | `/tryon/single` | Single garment try-on |
| POST | `/tryon/chain` | Multi-garment outfit (up to 5) |

**Single try-on example:**
```json
POST /tryon/single
{
  "person_image_url": "https://...",
  "garment_image_url": "https://...",
  "category": "topwear",
  "pose": "front"
}
```

**Chain try-on (shirt + jeans + shoes):**
```json
POST /tryon/chain
{
  "person_image_url": "https://...",
  "garments": [
    {"garment_image_url": "https://...", "category": "topwear"},
    {"garment_image_url": "https://...", "category": "bottomwear"},
    {"garment_image_url": "https://...", "category": "footwear"}
  ]
}
```

### Avatar

| Method | Endpoint | Description |
|---|---|---|
| POST | `/avatar/create` | Photo → 3D mesh + measurements |
| POST | `/avatar/size-recommendation` | Get size + fit score |
| GET  | `/avatar/brands` | List brands with size charts |

**Create avatar:**
```json
POST /avatar/create
{
  "photo_url": "https://...",
  "measurements": {
    "height_cm": 175,
    "weight_kg": 70
  },
  "user_id": "user_abc"
}
```

### Ethnic Wear

| Method | Endpoint | Description |
|---|---|---|
| POST | `/ethnic/tryon` | Saree / lehenga / kurta / sherwani |
| GET  | `/ethnic/draping-styles` | Available saree styles |
| GET  | `/ethnic/garment-types` | Supported ethnic garments |

**Saree try-on:**
```json
POST /ethnic/tryon
{
  "person_image_url": "https://...",
  "garment_image_url": "https://...",
  "garment_type": "saree",
  "draping_style": "nivi"
}
```

### Other

| Method | Endpoint | Description |
|---|---|---|
| POST | `/background/remove` | Remove image background |
| POST | `/multiview/generate` | 5-angle outfit try-on |
| GET  | `/health` | Dependency health check |

---

## Deploy (HuggingFace Spaces — Free GPU)

1. Create new Space at huggingface.co/spaces
2. Select `Docker` SDK
3. Push this repo as the Space repo
4. Add all `.env` vars as Space Secrets
5. Space auto-builds and deploys with free T4 GPU

**Dockerfile** (create if deploying to HF):
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "7860"]
```

HF Spaces expose port 7860 by default.

---

## Architecture

```
Request → FastAPI router → Service layer → HuggingFace API
                                        → Supabase Storage (result)
                        → Cache check   → Return immediately if cached
```

**Multi-garment chain:**
```
person → IDM-VTON(topwear) → result1
result1 → IDM-VTON(bottomwear) → result2
result2 → IDM-VTON(footwear) → final
```

**Ethnic wear (saree example):**
```
person → IDM-VTON(blouse) → IDM-VTON(petticoat) → IDM-VTON(saree drape) → final
```

---

## Cache

Two-tier:
- **L1**: In-memory LRU (200 entries, session-scoped, instant)
- **L2**: Supabase `tryon_cache` table (persistent across restarts)

Same person + same garment + same pose = skip inference, return cached URL.

---

## Free Limits

| Service | Limit |
|---|---|
| HuggingFace IDM-VTON | ~30 req/hr |
| Supabase DB | 500MB |
| Supabase Storage | 1GB |
| Supabase Realtime | 2GB transfer |
| HF Spaces (deploy) | Free with queue |

For higher volume: Replicate.com free trial gives ~50 additional try-on calls.
