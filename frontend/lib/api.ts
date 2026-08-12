import axios from "axios";
import type {
  Product, TryOnResult, ChainTryOnResult, Avatar, Measurements,
  SizeRecommendation, WardrobeItem, Outfit, ViewImage, Weather, OutfitSuggestion,
} from "@/types";

const BASE_URL = process.env.NEXT_PUBLIC_BACKEND_URL || "http://localhost:8000";

const api = axios.create({
  baseURL: BASE_URL,
  timeout: 120_000, // 2 min — try-on can take ~35s
  headers: { "Content-Type": "application/json" },
});

// Attach Clerk token if available
api.interceptors.request.use(async (config) => {
  try {
    // @ts-ignore – window.Clerk set by ClerkProvider
    const token = await window.Clerk?.session?.getToken();
    if (token) config.headers.Authorization = `Bearer ${token}`;
  } catch {}
  return config;
});

// ── Products ──────────────────────────────────────────────────────────────────
export async function listProducts(params: {
  category?: string;
  sub_category?: string;
  gender?: string;
  brand?: string;
  color?: string;
  min_price?: number;
  max_price?: number;
  page?: number;
  limit?: number;
}) {
  const r = await api.get("/products/", { params });
  return r.data as { products: Product[]; total: number; has_more: boolean };
}

export async function searchProducts(q: string, gender?: string, page = 1) {
  const r = await api.get("/products/search", { params: { q, gender, page } });
  return r.data as { products: Product[]; total: number };
}

export async function getProduct(id: string) {
  const r = await api.get(`/products/${id}`);
  return r.data as Product;
}

export async function getCategories() {
  const r = await api.get("/products/categories");
  return r.data.categories as { id: string; label: string; sub_categories: string[] }[];
}

export async function getBrands(category?: string) {
  const r = await api.get("/products/brands", { params: { category } });
  return r.data.brands as string[];
}

export async function getRandomProducts(n = 12, category?: string) {
  const r = await api.get("/products/random", { params: { n, category } });
  return r.data.products as Product[];
}

export interface CatalogStats {
  total: number;
  by_category: Record<string, number>;
  by_gender: Record<string, number>;
  by_source: Record<string, number>;
}

export async function getCatalogStats() {
  const r = await api.get("/products/stats");
  return r.data as CatalogStats;
}

export async function getDatasetSources() {
  const r = await api.get("/products/sources");
  return r.data.sources as { id: string; label: string }[];
}

// ── Try-On ────────────────────────────────────────────────────────────────────
export async function singleTryOn(
  person_image_url: string,
  garment_image_url: string,
  category = "topwear",
  pose = "front",
) {
  const r = await api.post("/tryon/single", { person_image_url, garment_image_url, category, pose });
  return r.data as TryOnResult;
}

export async function chainTryOn(
  person_image_url: string,
  garments: { garment_image_url: string; category: string }[],
  pose = "front",
  user_id?: string,
) {
  const r = await api.post("/tryon/chain", { person_image_url, garments, pose, user_id });
  return r.data as ChainTryOnResult;
}

// ── Avatar ────────────────────────────────────────────────────────────────────
export async function createAvatar(
  photo_url: string,
  measurements: Measurements,
  user_id?: string,
) {
  const r = await api.post("/avatar/create", { photo_url, measurements, user_id });
  return r.data as Avatar;
}

export async function getSizeRecommendation(
  measurements: Measurements,
  brand: string,
  category: string,
) {
  const r = await api.post("/avatar/size-recommendation", { measurements, brand, category });
  return r.data as SizeRecommendation;
}

export async function getAvatarBrands() {
  const r = await api.get("/avatar/brands");
  return r.data.brands as string[];
}

// ── Background ────────────────────────────────────────────────────────────────
export async function removeBg(image_url: string) {
  const r = await api.post("/background/remove", { image_url });
  return r.data.result_image_url as string;
}

// ── Multi-View ────────────────────────────────────────────────────────────────
export async function generateMultiView(
  person_image_url: string,
  garments: { garment_image_url: string; category: string }[],
  user_id?: string,
) {
  const r = await api.post("/multiview/generate", { person_image_url, garments, user_id });
  return r.data.views as ViewImage[];
}

// ── Ethnic Try-On ─────────────────────────────────────────────────────────────
export async function ethnicTryOn(payload: {
  person_image_url: string;
  garment_image_url: string;
  garment_type: string;
  draping_style?: string;
  dupatta_image_url?: string;
  blouse_image_url?: string;
  user_id?: string;
}) {
  const r = await api.post("/ethnic/tryon", payload);
  return r.data;
}

export async function getDrapingStyles() {
  const r = await api.get("/ethnic/draping-styles");
  return r.data.styles as { id: string; name: string; description: string }[];
}

// ── Outfits ───────────────────────────────────────────────────────────────────
export async function saveOutfit(payload: {
  user_id: string;
  name?: string;
  items: { product_id: string; garment_url: string; category: string; name?: string; brand?: string; price?: number }[];
  preview_image_url?: string;
  occasion?: string;
  total_price?: number;
  is_public?: boolean;
}) {
  const r = await api.post("/outfits/", payload);
  return r.data as { outfit_id: string };
}

export async function getUserOutfits(user_id: string, page = 1) {
  const r = await api.get(`/outfits/user/${user_id}`, { params: { page } });
  return r.data as { outfits: Outfit[]; total: number };
}

export async function getCommunityFeed(page = 1, occasion?: string, sort_by = "likes") {
  const r = await api.get("/outfits/community", { params: { page, occasion, sort_by } });
  return r.data as { outfits: Outfit[]; total: number };
}

export async function likeOutfit(outfit_id: string) {
  const r = await api.post(`/outfits/${outfit_id}/like`);
  return r.data.likes as number;
}

export async function deleteOutfit(outfit_id: string, user_id: string) {
  await api.delete(`/outfits/${outfit_id}`, { params: { user_id } });
}

// ── Wardrobe ──────────────────────────────────────────────────────────────────
export async function getUserWardrobe(user_id: string, category?: string, page = 1) {
  const r = await api.get(`/wardrobe/${user_id}`, { params: { category, page } });
  return r.data as { items: WardrobeItem[]; total: number };
}

export async function deleteWardrobeItem(user_id: string, item_id: string) {
  await api.delete(`/wardrobe/${user_id}/${item_id}`);
}

// ── AI Stylist ────────────────────────────────────────────────────────────────
export async function suggestOutfit(payload: {
  occasion: string;
  gender?: string;
  city?: string;
  skin_tone?: string;
  measurements?: Measurements;
}) {
  const r = await api.post("/stylist/suggest", payload);
  return r.data as { suggestion: OutfitSuggestion; products: Record<string, Product>; weather?: Weather };
}

export async function getBodyAdvice(measurements: Measurements, gender = "male") {
  const r = await api.post("/stylist/body-advice", { measurements, gender });
  return r.data.advice;
}

export async function getWeather(city: string) {
  const r = await api.get("/stylist/weather", { params: { city } });
  return r.data.weather as Weather;
}

export async function generateCaption(outfit_items: { name: string; brand?: string }[], occasion: string) {
  const r = await api.post("/stylist/caption", { outfit_items, occasion });
  return r.data.caption as string;
}

// ── Users ─────────────────────────────────────────────────────────────────────
export async function getUserProfile(user_id: string) {
  const r = await api.get(`/users/${user_id}`);
  return r.data;
}

export async function upsertProfile(payload: {
  user_id: string;
  name?: string;
  email?: string;
  gender?: string;
  height_cm?: number;
  weight_kg?: number;
  chest_cm?: number;
  waist_cm?: number;
  hip_cm?: number;
  shoulder_cm?: number;
  inseam_cm?: number;
  skin_tone?: string;
  preferred_brands?: string[];
  preferred_colors?: string[];
  city?: string;
}) {
  const r = await api.post("/users/", payload);
  return r.data;
}

export async function recordSizeFeedback(user_id: string, brand: string, category: string, size_worn: string, fit_feedback: string) {
  await api.post("/users/size-feedback", { user_id, brand, category, size_worn, fit_feedback });
}

// ── Health ────────────────────────────────────────────────────────────────────
export async function checkHealth() {
  const r = await api.get("/health");
  return r.data;
}

// ── Consent ───────────────────────────────────────────────────────────────────
export async function acceptConsent(user_id: string, photo_url: string, consent_version = "v1") {
  const r = await api.post("/consent/accept", { user_id, photo_url, consent_version });
  return r.data as { success: boolean; consent_id: string };
}

export async function checkConsentStatus(user_id: string) {
  const r = await api.get("/consent/status", { params: { user_id } });
  return r.data.has_consented as boolean;
}

export async function deletePhoto(user_id: string, photo_url?: string) {
  const r = await api.post("/consent/delete-photo", { user_id, photo_url });
  return r.data as { success: boolean; deleted_count: number };
}

export async function requestFullErasure(user_id: string) {
  const r = await api.delete("/consent/full-erasure", { params: { user_id } });
  return r.data;
}

// ── Async Jobs (try-on as job queue, avoids blocking on slow requests) ───────
export interface JobResponse {
  job_id: string | null;
  status: "queued" | "processing" | "done" | "failed";
  progress?: number;
  result?: any;
  error?: string;
  cached?: boolean;
}

export async function submitSingleTryOnJob(
  person_image_url: string,
  garment_image_url: string,
  category = "topwear",
  pose = "front",
) {
  const r = await api.post("/tryon/single/async", { person_image_url, garment_image_url, category, pose });
  return r.data as JobResponse;
}

export async function submitChainTryOnJob(
  person_image_url: string,
  garments: { garment_image_url: string; category: string }[],
  pose = "front",
  user_id?: string,
) {
  const r = await api.post("/tryon/chain/async", { person_image_url, garments, pose, user_id });
  return r.data as JobResponse;
}

export async function pollJob(job_id: string) {
  const r = await api.get(`/jobs/${job_id}`);
  return r.data as JobResponse;
}

/**
 * Poll a job until it's done or failed. Calls onProgress on each tick.
 * Used by useTryOnJob hook.
 */
export async function pollJobUntilComplete(
  job_id: string,
  onProgress?: (job: JobResponse) => void,
  intervalMs = 2000,
  timeoutMs = 180_000,
): Promise<JobResponse> {
  const start = Date.now();
  while (Date.now() - start < timeoutMs) {
    const job = await pollJob(job_id);
    onProgress?.(job);
    if (job.status === "done" || job.status === "failed") return job;
    await new Promise((res) => setTimeout(res, intervalMs));
  }
  throw new Error("Job polling timed out");
}
