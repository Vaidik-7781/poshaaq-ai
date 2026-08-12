"""
Centralized configuration using pydantic-settings.
All env vars read from .env file or system environment.
Import `settings` anywhere instead of os.getenv().
"""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── Supabase ──────────────────────────────────────────────
    supabase_url: str = ""
    supabase_service_key: str = ""
    supabase_bucket: str = "poshaaq-assets"

    # ── HuggingFace ───────────────────────────────────────────
    hf_token: str = ""
    idm_vton_space: str = "yisol/IDM-VTON"
    smplx_space: str = "multimodalart/smpl-to-3d"

    # ── Replicate (IDM-VTON fallback) ─────────────────────────
    replicate_api_token: str = ""
    replicate_vton_model: str = "cuuupid/idm-vton:906425dbca90663ff5427624839572cc56ea7d380343d13e2a4c4b09d7f0f23"

    # ── Groq (AI Stylist) ─────────────────────────────────────
    groq_api_key: str = ""
    groq_model: str = "llama-3.1-8b-instant"

    # ── OpenWeatherMap ────────────────────────────────────────
    openweather_api_key: str = ""

    # ── Clerk (Auth) ──────────────────────────────────────────
    clerk_secret_key: str = ""
    clerk_publishable_key: str = ""

    # ── CORS ──────────────────────────────────────────────────
    frontend_url: str = "http://localhost:3000"
    allowed_origins: str = "http://localhost:3000,http://localhost:3001"

    # ── App ───────────────────────────────────────────────────
    environment: str = "development"
    log_level: str = "INFO"
    port: int = 8000

    # ── Rate limits ───────────────────────────────────────────
    hf_max_requests_per_hour: int = 28      # HF free = 30, keep buffer
    replicate_max_requests_per_day: int = 45  # Replicate trial buffer

    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    @property
    def origins_list(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]

    @property
    def supabase_configured(self) -> bool:
        return bool(self.supabase_url and self.supabase_service_key)

    @property
    def hf_configured(self) -> bool:
        return bool(self.hf_token)

    @property
    def groq_configured(self) -> bool:
        return bool(self.groq_api_key)

    @property
    def replicate_configured(self) -> bool:
        return bool(self.replicate_api_token)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


# single shared instance — import this everywhere
settings = get_settings()
