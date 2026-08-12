"""
Pytest fixtures shared across all test files.
"""
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from unittest.mock import AsyncMock, MagicMock, patch

from main import app


@pytest_asyncio.fixture
async def client():
    """Async HTTP test client wired to the FastAPI app."""
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as c:
        yield c


@pytest.fixture
def mock_supabase():
    """Mock Supabase client to avoid real DB calls in tests."""
    with patch("utils.supabase_client._client") as mock_client:
        # default: return empty results
        mock_table = MagicMock()
        mock_table.select.return_value   = mock_table
        mock_table.insert.return_value   = mock_table
        mock_table.upsert.return_value   = mock_table
        mock_table.update.return_value   = mock_table
        mock_table.delete.return_value   = mock_table
        mock_table.eq.return_value       = mock_table
        mock_table.in_.return_value      = mock_table
        mock_table.limit.return_value    = mock_table
        mock_table.range.return_value    = mock_table
        mock_table.order.return_value    = mock_table
        mock_table.single.return_value   = mock_table
        mock_table.execute.return_value  = MagicMock(data=[], count=0)
        mock_client.table.return_value   = mock_table
        yield mock_client


@pytest.fixture
def mock_hf_tryon():
    """Mock IDM-VTON HuggingFace call."""
    with patch("services.idm_vton.run_tryon", new_callable=AsyncMock) as mock:
        mock.return_value = "https://supabase.example.com/tryons/test_result.png"
        yield mock


@pytest.fixture
def mock_mediapipe():
    """Mock MediaPipe measurement extraction."""
    with patch("services.mediapipe_service.get_body_measurements", new_callable=AsyncMock) as mock:
        mock.return_value = {
            "height_cm": 175.0,
            "shoulder_width_cm": 42.0,
            "chest_cm": 94.0,
            "waist_cm": 78.0,
            "hip_cm": 96.0,
            "inseam_cm": 80.0,
            "arm_length_cm": 60.0,
            "torso_length_cm": 52.0,
            "confidence": 0.92,
        }
        yield mock


@pytest.fixture
def mock_groq():
    """Mock Groq AI stylist call."""
    with patch("services.ai_stylist.suggest_outfit", new_callable=AsyncMock) as mock:
        mock.return_value = {
            "top_id":       "prod_001",
            "bottom_id":    "prod_002",
            "shoes_id":     "prod_003",
            "accessory_id": None,
            "occasion_tip": "Great casual college look.",
            "color_story":  "Blue and white palette",
            "confidence":   0.85,
        }
        yield mock


# ── Sample data ───────────────────────────────────────────────────────────────

SAMPLE_PERSON_URL  = "https://images.example.com/person.jpg"
SAMPLE_GARMENT_URL = "https://images.example.com/shirt.jpg"

SAMPLE_MEASUREMENTS = {
    "height_cm": 175,
    "weight_kg": 70,
    "chest_cm":  94,
    "waist_cm":  78,
    "hip_cm":    96,
    "shoulder_cm": 42,
    "inseam_cm": 80,
}

SAMPLE_PRODUCTS = [
    {"id": "prod_001", "name": "Blue Cotton Shirt", "brand": "Roadster",
     "category": "topwear", "sub_category": "shirts", "price": 1299,
     "color": "Blue", "image_url": "https://img.example.com/shirt.jpg", "gender": "male"},
    {"id": "prod_002", "name": "Dark Blue Jeans", "brand": "Levi's",
     "category": "bottomwear", "sub_category": "jeans", "price": 2499,
     "color": "Blue", "image_url": "https://img.example.com/jeans.jpg", "gender": "unisex"},
    {"id": "prod_003", "name": "White Sneakers", "brand": "Adidas",
     "category": "footwear", "sub_category": "sneakers", "price": 3999,
     "color": "White", "image_url": "https://img.example.com/shoes.jpg", "gender": "unisex"},
]
