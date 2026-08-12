"""
Size recommendation engine.
Loads brand size charts from data/size_charts.json.
Calculates:
  - Recommended size (S/M/L/XL or 28/30/32...)
  - Fit score 0–100
  - Per-zone fit status (shoulders/chest/waist/hips)
"""
import json
import logging
import math
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from models.requests import BodyMeasurements, GarmentCategory
from models.responses import FitZone, FitZoneDetail, SizeRecommendation

logger = logging.getLogger(__name__)

_SIZE_CHARTS: Optional[Dict] = None
_CHARTS_PATH = Path(__file__).parent.parent / "data" / "size_charts.json"


def _load_charts() -> Dict:
    global _SIZE_CHARTS
    if _SIZE_CHARTS is None:
        with open(_CHARTS_PATH) as f:
            _SIZE_CHARTS = json.load(f)
        logger.info(f"Loaded size charts for {len(_SIZE_CHARTS)} brands")
    return _SIZE_CHARTS


# ── Zone definitions per category ────────────────────────────────────────────

TOPWEAR_ZONES = [
    ("shoulder_cm", "shoulder_width_cm", "shoulders"),
    ("chest_cm",    "chest_cm",          "chest"),
    ("waist_cm",    "waist_cm",          "waist"),
]

BOTTOMWEAR_ZONES = [
    ("waist_cm", "waist_cm", "waist"),
    ("hip_cm",   "hip_cm",   "hips"),
]

FOOTWEAR_ZONES = [
    ("foot_length_cm", "foot_length_cm", "foot length"),
]


def _zone_fit(user_val: float, chart_min: float, chart_max: float) -> Tuple[FitZone, float]:
    """
    Classify fit for one body zone.
    Returns (FitZone, deviation_cm).
    """
    mid = (chart_min + chart_max) / 2
    deviation = user_val - mid
    tolerance = (chart_max - chart_min) / 2

    if abs(deviation) <= tolerance:
        return FitZone.PERFECT, round(deviation, 1)
    elif abs(deviation) <= tolerance * 1.7:
        return FitZone.SLIGHTLY, round(deviation, 1)
    else:
        return FitZone.POOR, round(deviation, 1)


def _score_from_zones(zone_details: List[FitZoneDetail]) -> int:
    """
    Convert zone statuses to 0–100 fit score.
    PERFECT=100, SLIGHTLY=70, POOR=30 — weighted average.
    """
    if not zone_details:
        return 75
    weights = {FitZone.PERFECT: 100, FitZone.SLIGHTLY: 70, FitZone.POOR: 30}
    avg = sum(weights[z.status] for z in zone_details) / len(zone_details)
    return int(avg)


def _user_val(measurements: BodyMeasurements, key: str) -> Optional[float]:
    return getattr(measurements, key, None)


# ── Main recommendation function ──────────────────────────────────────────────

def recommend_size(
    measurements: BodyMeasurements,
    brand: str,
    category: str,
) -> SizeRecommendation:
    """
    Find best-fit size for given brand + category.
    Falls back to generic if brand not in charts.
    """
    charts  = _load_charts()
    brand_lc = brand.lower().strip()

    # find brand (fuzzy — first partial match)
    brand_data = None
    for b, data in charts.items():
        if brand_lc in b.lower() or b.lower() in brand_lc:
            brand_data = data
            break

    if brand_data is None:
        logger.warning(f"Brand '{brand}' not in size charts, using generic")
        brand_data = charts.get("generic", {})

    cat_key = _category_key(category)
    cat_data = brand_data.get(cat_key)

    if cat_data is None:
        return _generic_recommendation(measurements, category)

    # find best size
    best_size  = None
    best_score = -1
    best_zones: List[FitZoneDetail] = []

    zones_def = _zones_for_category(category)

    for size_label, size_ranges in cat_data.items():
        zones: List[FitZoneDetail] = []
        for chart_key, user_key, zone_name in zones_def:
            if chart_key not in size_ranges:
                continue
            user_v = _user_val(measurements, user_key)
            if user_v is None:
                continue
            rng       = size_ranges[chart_key]
            status, dev = _zone_fit(user_v, rng[0], rng[1])
            zones.append(FitZoneDetail(zone=zone_name, status=status, deviation_cm=dev))

        score = _score_from_zones(zones)
        if score > best_score:
            best_score = score
            best_size  = size_label
            best_zones = zones

    if best_size is None:
        return _generic_recommendation(measurements, category)

    note = _fit_note(best_score, best_zones)

    return SizeRecommendation(
        recommended_size=best_size,
        fit_score=best_score,
        fit_zones=best_zones,
        size_notes=note,
        brand=brand,
        category=category,
    )


def _category_key(category: str) -> str:
    mapping = {
        "topwear":    "tops",
        "bottomwear": "bottoms",
        "footwear":   "footwear",
        "ethnic":     "tops",
        "accessory":  "tops",
    }
    return mapping.get(category.lower(), "tops")


def _zones_for_category(category: str) -> list:
    cat = category.lower()
    if cat in ("topwear", "ethnic"):
        return TOPWEAR_ZONES
    elif cat == "bottomwear":
        return BOTTOMWEAR_ZONES
    elif cat == "footwear":
        return FOOTWEAR_ZONES
    return TOPWEAR_ZONES


def _fit_note(score: int, zones: List[FitZoneDetail]) -> str:
    if score >= 90:
        return "Perfect fit based on your measurements."
    poor_zones = [z.zone for z in zones if z.status == FitZone.POOR]
    tight_zones = [z.zone for z in zones if z.status == FitZone.SLIGHTLY and z.deviation_cm > 0]
    loose_zones = [z.zone for z in zones if z.status == FitZone.SLIGHTLY and z.deviation_cm < 0]

    parts = []
    if poor_zones:
        parts.append(f"May not fit well at: {', '.join(poor_zones)}.")
    if tight_zones:
        parts.append(f"Slightly snug at: {', '.join(tight_zones)}.")
    if loose_zones:
        parts.append(f"Slightly loose at: {', '.join(loose_zones)}.")
    if not parts:
        return "Good fit with minor variations expected."
    return " ".join(parts)


def _generic_recommendation(m: BodyMeasurements, category: str) -> SizeRecommendation:
    """Fallback: rule-based generic sizing."""
    chest = m.chest_cm or 90
    waist = m.waist_cm or 75

    if category.lower() in ("topwear", "ethnic"):
        if chest < 80:   size = "XS"
        elif chest < 88: size = "S"
        elif chest < 96: size = "M"
        elif chest < 104: size = "L"
        elif chest < 112: size = "XL"
        else:             size = "XXL"
    else:
        if waist < 66:   size = "28"
        elif waist < 71: size = "30"
        elif waist < 76: size = "32"
        elif waist < 81: size = "34"
        elif waist < 86: size = "36"
        else:             size = "38"

    return SizeRecommendation(
        recommended_size=size,
        fit_score=75,
        fit_zones=[],
        size_notes="Based on standard sizing. We recommend trying the next size if between sizes.",
        brand="Generic",
        category=category,
    )
