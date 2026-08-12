"""
POSHAAQ.AI — Backend API
FastAPI application root.

Routes:
  GET  /                  → API info
  GET  /health            → health check + dependency status
  POST /tryon/single      → single garment try-on
  POST /tryon/chain       → multi-garment outfit try-on
  POST /avatar/create     → photo → 3D avatar mesh
  POST /avatar/size-recommendation
  GET  /avatar/brands
  POST /background/remove → background removal
  POST /multiview/generate → 5-angle try-on
  POST /ethnic/tryon      → saree / lehenga / kurta / sherwani
  GET  /ethnic/draping-styles
  GET  /ethnic/garment-types
"""
import logging
import os
import time
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from routers import admin, avatar, background, consent, ethnic, jobs, multiview, outfits, products, stylist, tryon, users, wardrobe, webhooks
from utils.cache import memory_cache_stats
from utils.rate_limiter import all_limiter_status
from utils.supabase_client import init_supabase
from config import settings

# ── Logging ───────────────────────────────────────────────────────────────────

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s — %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


# ── Lifespan ──────────────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("=" * 60)
    logger.info("  POSHAAQ.AI backend starting up")
    logger.info("=" * 60)

    # validate env
    required = ["SUPABASE_URL", "SUPABASE_SERVICE_KEY", "HF_TOKEN"]
    missing  = [k for k in required if not os.getenv(k)]
    if missing:
        logger.warning(f"Missing env vars: {missing} — some features may fail")

    # initialise Supabase client
    try:
        init_supabase()
        logger.info("✓ Supabase connected")
    except Exception as exc:
        logger.error(f"✗ Supabase init failed: {exc}")

    logger.info("✓ All routers ready")
    logger.info("=" * 60)

    yield   # app runs here

    logger.info("POSHAAQ.AI backend shutting down")


# ── App ───────────────────────────────────────────────────────────────────────

app = FastAPI(
    title="POSHAAQ.AI API",
    description=(
        "Virtual fashion try-on backend. "
        "Personalized 3D avatars, multi-garment chaining, "
        "ethnic wear simulation, AI size recommendation."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)


# ── CORS ──────────────────────────────────────────────────────────────────────

ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:3001",
    "https://poshaaq.vercel.app",
    "https://poshaaq-ai.vercel.app",
    os.getenv("FRONTEND_URL", ""),
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o for o in ALLOWED_ORIGINS if o],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


# ── Request logging middleware ────────────────────────────────────────────────

@app.middleware("http")
async def log_requests(request: Request, call_next):
    t0       = time.perf_counter()
    response = await call_next(request)
    elapsed  = int((time.perf_counter() - t0) * 1000)
    logger.info(
        f"{request.method:6s} {request.url.path:<40s} "
        f"→ {response.status_code}  ({elapsed}ms)"
    )
    return response


# ── Global error handler ──────────────────────────────────────────────────────

@app.exception_handler(Exception)
async def global_exc_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception on {request.url.path}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"success": False, "error": "Internal server error", "detail": str(exc)},
    )


# ── Routers ───────────────────────────────────────────────────────────────────

app.include_router(tryon.router,      prefix="/tryon",      tags=["Try-On"])
app.include_router(avatar.router,     prefix="/avatar",     tags=["Avatar"])
app.include_router(background.router, prefix="/background", tags=["Background"])
app.include_router(multiview.router,  prefix="/multiview",  tags=["Multi-View"])
app.include_router(ethnic.router,     prefix="/ethnic",     tags=["Ethnic Wear"])
app.include_router(products.router,   prefix="/products",   tags=["Products"])
app.include_router(outfits.router,    prefix="/outfits",    tags=["Outfits"])
app.include_router(wardrobe.router,   prefix="/wardrobe",   tags=["Wardrobe"])
app.include_router(stylist.router,    prefix="/stylist",    tags=["AI Stylist"])
app.include_router(users.router,      prefix="/users",      tags=["Users"])
app.include_router(jobs.router,       prefix="/jobs",       tags=["Jobs"])
app.include_router(consent.router,    prefix="/consent",    tags=["Consent"])
app.include_router(webhooks.router,   prefix="/webhooks",   tags=["Webhooks"])
app.include_router(admin.router,      prefix="/admin",      tags=["Admin"])


# ── Base routes ───────────────────────────────────────────────────────────────

@app.get("/", tags=["Meta"])
async def root():
    return {
        "service": "POSHAAQ.AI Backend",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "try_on":        "/tryon/single  |  /tryon/chain",
            "avatar":        "/avatar/create  |  /avatar/size-recommendation",
            "background":    "/background/remove",
            "multi_view":    "/multiview/generate",
            "ethnic_wear":   "/ethnic/tryon",
        },
    }


@app.get("/health", tags=["Meta"])
async def health():
    """Dependency health check."""
    deps = {}

    # Supabase
    try:
        from utils.supabase_client import get_client
        get_client().table("products").select("id").limit(1).execute()
        deps["supabase"] = "ok"
    except Exception as e:
        deps["supabase"] = f"error: {e}"

    # HuggingFace token present
    deps["huggingface"] = "token_set" if settings.hf_token else "no_token"

    # Groq
    deps["groq"] = "token_set" if settings.groq_api_key else "no_token"
    # Cache stats
    cache = memory_cache_stats()
    rate  = all_limiter_status()

    overall = "ok" if all("error" not in v for v in deps.values()) else "degraded"

    return {
        "status": overall,
        "service": "poshaaq-backend",
        "version": "1.0.0",
        "dependencies": deps,
        "cache": cache,
        "rate_limits": rate,
    }


# ── Dev runner ────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
    )
