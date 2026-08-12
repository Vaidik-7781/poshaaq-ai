from pydantic import BaseModel, HttpUrl, Field, validator
from typing import Optional, List
from enum import Enum


class GarmentCategory(str, Enum):
    TOPWEAR   = "topwear"
    BOTTOMWEAR = "bottomwear"
    FOOTWEAR  = "footwear"
    ACCESSORY = "accessory"
    ETHNIC    = "ethnic"


class PoseType(str, Enum):
    FRONT    = "front"
    BACK     = "back"
    LEFT     = "left"
    RIGHT    = "right"
    CLOSEUP  = "closeup"
    CASUAL   = "casual"
    FORMAL   = "formal"


class EthnicGarmentType(str, Enum):
    SAREE    = "saree"
    LEHENGA  = "lehenga"
    KURTA    = "kurta"
    SHERWANI = "sherwani"
    SALWAR   = "salwar"
    ANARKALI = "anarkali"


class SareeDrapingStyle(str, Enum):
    NIVI         = "nivi"
    BENGALI      = "bengali"
    GUJARATI     = "gujarati"
    MAHARASHTRIAN = "maharashtrian"
    KASHMIRI     = "kashmiri"


class GarmentItem(BaseModel):
    garment_image_url: str
    category: GarmentCategory
    product_id: Optional[str] = None
    fabric_type: Optional[str] = None


class BodyMeasurements(BaseModel):
    height_cm: float = Field(..., ge=100, le=250)
    weight_kg: float = Field(..., ge=30, le=200)
    chest_cm: Optional[float] = Field(None, ge=50, le=160)
    waist_cm: Optional[float] = Field(None, ge=40, le=150)
    hip_cm: Optional[float] = Field(None, ge=50, le=180)
    shoulder_cm: Optional[float] = Field(None, ge=30, le=70)
    inseam_cm: Optional[float] = Field(None, ge=50, le=120)


# ── Try-On ──────────────────────────────────────────────────────────────────

class TryOnRequest(BaseModel):
    person_image_url: str
    garment_image_url: str
    category: GarmentCategory = GarmentCategory.TOPWEAR
    pose: PoseType = PoseType.FRONT
    denoise_steps: int = Field(default=30, ge=10, le=50)
    user_id: Optional[str] = None

    class Config:
        use_enum_values = True


class ChainTryOnRequest(BaseModel):
    person_image_url: str
    garments: List[GarmentItem] = Field(..., min_items=1, max_items=5)
    pose: PoseType = PoseType.FRONT
    user_id: Optional[str] = None

    @validator("garments")
    def order_garments(cls, garments):
        # enforce correct layering order
        order = {
            GarmentCategory.TOPWEAR:    0,
            GarmentCategory.BOTTOMWEAR: 1,
            GarmentCategory.FOOTWEAR:   2,
            GarmentCategory.ACCESSORY:  3,
            GarmentCategory.ETHNIC:     0,
        }
        return sorted(garments, key=lambda g: order.get(g.category, 99))

    class Config:
        use_enum_values = True


# ── Avatar ───────────────────────────────────────────────────────────────────

class AvatarRequest(BaseModel):
    photo_url: str
    measurements: BodyMeasurements
    skin_tone_override: Optional[str] = None   # hex e.g. "#C68642"
    user_id: Optional[str] = None


class AvatarCustomizeRequest(BaseModel):
    avatar_id: str
    height_cm: Optional[float] = None
    weight_kg: Optional[float] = None
    skin_tone: Optional[str] = None
    hair_style: Optional[str] = None


# ── Background ───────────────────────────────────────────────────────────────

class BackgroundRemovalRequest(BaseModel):
    image_url: str
    output_format: str = "png"    # png keeps transparency
    user_id: Optional[str] = None


# ── Multi-View ───────────────────────────────────────────────────────────────

class MultiViewRequest(BaseModel):
    person_image_url: str
    garments: List[GarmentItem] = Field(..., min_items=1, max_items=5)
    poses: List[PoseType] = [
        PoseType.FRONT, PoseType.BACK,
        PoseType.LEFT, PoseType.RIGHT, PoseType.CLOSEUP
    ]
    user_id: Optional[str] = None

    class Config:
        use_enum_values = True


# ── Ethnic Wear ───────────────────────────────────────────────────────────────

class EthnicTryOnRequest(BaseModel):
    person_image_url: str
    garment_image_url: str
    garment_type: EthnicGarmentType
    draping_style: Optional[SareeDrapingStyle] = SareeDrapingStyle.NIVI
    dupatta_image_url: Optional[str] = None
    blouse_image_url: Optional[str] = None
    user_id: Optional[str] = None

    class Config:
        use_enum_values = True


# ── Size ─────────────────────────────────────────────────────────────────────

class SizeRecommendationRequest(BaseModel):
    measurements: BodyMeasurements
    brand: str
    category: GarmentCategory
    product_id: Optional[str] = None

    class Config:
        use_enum_values = True
