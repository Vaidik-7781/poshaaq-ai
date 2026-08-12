// ── Product ───────────────────────────────────────────────────────────────────
export interface Product {
  id: string;
  name: string;
  brand?: string;
  category: "topwear" | "bottomwear" | "footwear" | "accessory" | "ethnic";
  sub_category?: string;
  gender?: string;
  price?: number;
  original_price?: number;
  color?: string;
  fabric_type?: string;
  image_url: string;
  source_url?: string;
  dataset_source?: string;
  source_label?: string;
  ai_match_score?: number;
}

// ── Outfit ────────────────────────────────────────────────────────────────────
export interface OutfitItem {
  product_id: string;
  garment_url: string;
  category: string;
  name?: string;
  brand?: string;
  price?: number;
}

export interface Outfit {
  id: string;
  user_id: string;
  name?: string;
  items: OutfitItem[];
  preview_image_url?: string;
  occasion?: string;
  total_price?: number;
  is_public: boolean;
  likes: number;
  created_at: string;
}

// ── Avatar ────────────────────────────────────────────────────────────────────
export interface Measurements {
  height_cm: number;
  weight_kg: number;
  chest_cm?: number;
  waist_cm?: number;
  hip_cm?: number;
  shoulder_cm?: number;
  inseam_cm?: number;
  shoulder_width_cm?: number;
  arm_length_cm?: number;
}

export interface Avatar {
  id: string;
  user_id: string;
  mesh_url?: string;
  preview_image_url?: string;
  measurements: Measurements;
  skin_tone: string;
  created_at: string;
}

// ── User ──────────────────────────────────────────────────────────────────────
export interface UserProfile {
  user_id: string;
  name?: string;
  email?: string;
  gender?: string;
  measurements?: Measurements;
  skin_tone?: string;
  preferred_brands?: string[];
  preferred_colors?: string[];
  city?: string;
}

// ── Try-On ────────────────────────────────────────────────────────────────────
export type PoseType = "front" | "back" | "left" | "right" | "closeup";

export interface TryOnResult {
  result_image_url: string;
  cached: boolean;
  processing_time_ms: number;
  pose: PoseType;
}

export interface ChainTryOnResult {
  final_image_url: string;
  intermediate_urls: string[];
  total_garments: number;
  processing_time_ms: number;
}

// ── Multi-View ────────────────────────────────────────────────────────────────
export interface ViewImage {
  pose: PoseType;
  image_url: string;
}

// ── Size ──────────────────────────────────────────────────────────────────────
export interface FitZoneDetail {
  zone: string;
  status: "perfect" | "slightly" | "poor";
  deviation_cm: number;
}

export interface SizeRecommendation {
  recommended_size: string;
  fit_score: number;
  fit_zones: FitZoneDetail[];
  size_notes: string;
  brand: string;
  category: string;
}

// ── Wardrobe ──────────────────────────────────────────────────────────────────
export interface WardrobeItem {
  id: string;
  user_id: string;
  image_url: string;
  clean_image_url?: string;
  category?: string;
  color?: string;
  brand?: string;
  notes?: string;
  created_at: string;
}

// ── Stylist ───────────────────────────────────────────────────────────────────
export interface OutfitSuggestion {
  top_id: string | null;
  bottom_id: string | null;
  shoes_id: string | null;
  accessory_id: string | null;
  occasion_tip: string;
  color_story: string;
  confidence: number;
}

export interface Weather {
  city: string;
  temp_c: number;
  feels_like_c: number;
  condition: string;
  humidity_pct: number;
  temp_label: string;
  fabric_recommend: string[];
  fabric_avoid: string[];
  outfit_tip: string;
}

// ── Ethnic ────────────────────────────────────────────────────────────────────
export type EthnicGarmentType = "saree" | "lehenga" | "kurta" | "sherwani" | "salwar" | "anarkali";
export type DrapingStyle = "nivi" | "bengali" | "gujarati" | "maharashtrian" | "kashmiri";
