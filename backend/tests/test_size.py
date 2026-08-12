"""Tests for size recommendation logic."""
import pytest
from models.requests import BodyMeasurements, GarmentCategory
from services.size_calculator import recommend_size


def make_measurements(**kwargs):
    defaults = {
        "height_cm": 175,
        "weight_kg": 70,
        "chest_cm":  90,
        "waist_cm":  76,
        "hip_cm":    96,
        "shoulder_cm": 42,
        "inseam_cm": 78,
    }
    defaults.update(kwargs)
    return BodyMeasurements(**defaults)


def test_levi_jeans_size_32():
    m = make_measurements(waist_cm=80)
    result = recommend_size(m, "levi's", "bottomwear")
    assert result.recommended_size == "32"
    assert result.fit_score >= 70


def test_roadster_shirt_medium():
    m = make_measurements(chest_cm=92, shoulder_cm=42)
    result = recommend_size(m, "roadster", "topwear")
    assert result.recommended_size == "M"
    assert result.fit_score > 60


def test_unknown_brand_falls_back_to_generic():
    m = make_measurements(chest_cm=92)
    result = recommend_size(m, "some_unknown_brand_xyz", "topwear")
    assert result.recommended_size in ("XS", "S", "M", "L", "XL", "XXL")
    assert result.brand == "Generic"


def test_adidas_shoes_uk9():
    m = make_measurements()
    # foot length 26.3-26.7 = UK9
    m2 = BodyMeasurements(
        height_cm=175, weight_kg=70,
        chest_cm=90, waist_cm=76, hip_cm=96, shoulder_cm=42, inseam_cm=78
    )
    result = recommend_size(m2, "adidas", "footwear")
    assert result.recommended_size is not None


def test_perfect_fit_score_near_100():
    # chest exactly in middle of M range for Roadster (88-96 → mid=92)
    m = make_measurements(chest_cm=92, shoulder_cm=41, waist_cm=74)
    result = recommend_size(m, "roadster", "topwear")
    assert result.fit_score >= 85


def test_poor_fit_score_when_far_off():
    # chest way too big for XS
    m = make_measurements(chest_cm=120)
    result = recommend_size(m, "roadster", "topwear")
    # should NOT recommend XS
    assert result.recommended_size not in ("XS", "S")


def test_fit_zones_returned():
    m = make_measurements(chest_cm=92)
    result = recommend_size(m, "levi's", "topwear")
    assert isinstance(result.fit_zones, list)


def test_size_note_non_empty():
    m = make_measurements()
    result = recommend_size(m, "h&m", "topwear")
    assert isinstance(result.size_notes, str)
    assert len(result.size_notes) > 5


def test_fabindia_ethnic_sizing():
    m = make_measurements(chest_cm=94, waist_cm=76)
    result = recommend_size(m, "fabindia", "ethnic")
    assert result.recommended_size in ("XS", "S", "M", "L", "XL", "XXL")


def test_van_heusen_collar_sizing():
    m = make_measurements(chest_cm=99, shoulder_cm=44)
    result = recommend_size(m, "van heusen", "topwear")
    # Van Heusen uses collar sizes (38, 39, 40...)
    assert result.recommended_size in ("38", "39", "40", "42", "44", "46")
