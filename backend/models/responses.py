from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from enum import Enum


class FitZone(str, Enum):
    PERFECT  = "perfect"    # green
    SLIGHTLY  = "slightly"  # yellow — slightly tight/loose
    POOR     = "poor"       # red    — too tight/loose


class FitZoneDetail(BaseModel):
    zone: str                # e.g. "shoulders", "chest", "waist", "hips"
    status: FitZone
    deviation_cm: float      # how far off from ideal


class SizeRecommendation(BaseModel):
    recommended_size: str
    fit_score: int           # 0–100
    fit_zones: List[FitZoneDetail]
    size_notes: str
    brand: str
    category: str


# ── Try-On ───────────────────────────────────────────────────────────────────

class TryOnResponse(BaseModel):
    success: bool
    result_image_url: str
    cached: bool = False
    processing_time_ms: int
    pose: str
    session_id: Optional[str] = None


class ChainTryOnResponse(BaseModel):
    success: bool
    final_image_url: str
    intermediate_urls: List[str]   # one per garment layer
    total_garments: int
    cached: bool = False
    processing_time_ms: int
    session_id: Optional[str] = None


# ── Avatar ───────────────────────────────────────────────────────────────────

class DetectedMeasurements(BaseModel):
    height_cm: float
    shoulder_width_cm: float
    chest_cm: float
    waist_cm: float
    hip_cm: float
    inseam_cm: float
    arm_length_cm: float
    confidence: float      # 0.0 – 1.0, MediaPipe landmark confidence


class AvatarResponse(BaseModel):
    success: bool
    avatar_id: str
    mesh_url: str                      # .obj file URL in Supabase Storage
    preview_image_url: str             # rendered preview PNG
    detected_measurements: DetectedMeasurements
    skin_tone_hex: str
    processing_time_ms: int


# ── Background ───────────────────────────────────────────────────────────────

class BackgroundRemovalResponse(BaseModel):
    success: bool
    result_image_url: str
    processing_time_ms: int


# ── Multi-View ───────────────────────────────────────────────────────────────

class ViewImage(BaseModel):
    pose: str
    image_url: str


class MultiViewResponse(BaseModel):
    success: bool
    views: List[ViewImage]
    processing_time_ms: int
    session_id: Optional[str] = None


# ── Ethnic Wear ───────────────────────────────────────────────────────────────

class EthnicTryOnResponse(BaseModel):
    success: bool
    result_image_url: str
    garment_type: str
    draping_style: Optional[str] = None
    layers_applied: int
    processing_time_ms: int
    session_id: Optional[str] = None


# ── Generic ───────────────────────────────────────────────────────────────────

class ErrorResponse(BaseModel):
    success: bool = False
    error: str
    detail: Optional[str] = None
    retry_after_seconds: Optional[int] = None


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str
    dependencies: Dict[str, str]
