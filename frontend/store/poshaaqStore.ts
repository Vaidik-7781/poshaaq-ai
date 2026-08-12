import { create } from "zustand";
import type { Product, OutfitItem, Measurements, ViewImage, PoseType } from "@/types";

interface PoshaaqState {
  // ── Selected items for try-on ────────────────────────────────
  selectedItems: (Product & { selected?: boolean })[];
  addItem: (product: Product) => void;
  removeItem: (productId: string) => void;
  clearItems: () => void;
  toggleItem: (product: Product) => void;

  // ── Try-on state ──────────────────────────────────────────────
  currentTryOnResult: string | null;
  multiViewImages: ViewImage[];
  isGenerating: boolean;
  currentPose: PoseType;
  setTryOnResult: (url: string | null) => void;
  setMultiViewImages: (images: ViewImage[]) => void;
  setIsGenerating: (v: boolean) => void;
  setCurrentPose: (pose: PoseType) => void;

  // ── Avatar ────────────────────────────────────────────────────
  personPhotoUrl: string | null;
  avatarPreviewUrl: string | null;
  avatarMeshUrl: string | null;
  userMeasurements: Measurements | null;
  skinTone: string;
  setPersonPhoto: (url: string) => void;
  setAvatar: (preview: string, mesh?: string) => void;
  setMeasurements: (m: Measurements) => void;
  setSkinTone: (hex: string) => void;

  // ── UI state ──────────────────────────────────────────────────
  sidebarOpen: boolean;
  activePose: PoseType;
  activeViewIndex: number;
  setSidebarOpen: (v: boolean) => void;
  setActivePose: (p: PoseType) => void;
  setActiveViewIndex: (i: number) => void;

  // ── Outfit cart total ─────────────────────────────────────────
  totalPrice: () => number;
}

export const usePoshaaqStore = create<PoshaaqState>((set, get) => ({
  // ── Selected items ────────────────────────────────────────────
  selectedItems: [],
  addItem: (product) =>
    set((s) => {
      if (s.selectedItems.find((i) => i.id === product.id)) return s;
      if (s.selectedItems.length >= 5) return s; // max 5 garments
      return { selectedItems: [...s.selectedItems, { ...product, selected: true }] };
    }),
  removeItem: (id) =>
    set((s) => ({ selectedItems: s.selectedItems.filter((i) => i.id !== id) })),
  clearItems: () => set({ selectedItems: [] }),
  toggleItem: (product) => {
    const exists = get().selectedItems.find((i) => i.id === product.id);
    if (exists) get().removeItem(product.id);
    else get().addItem(product);
  },

  // ── Try-on ────────────────────────────────────────────────────
  currentTryOnResult: null,
  multiViewImages: [],
  isGenerating: false,
  currentPose: "front",
  setTryOnResult: (url) => set({ currentTryOnResult: url }),
  setMultiViewImages: (images) => set({ multiViewImages: images }),
  setIsGenerating: (v) => set({ isGenerating: v }),
  setCurrentPose: (pose) => set({ currentPose: pose }),

  // ── Avatar ────────────────────────────────────────────────────
  personPhotoUrl: null,
  avatarPreviewUrl: null,
  avatarMeshUrl: null,
  userMeasurements: null,
  skinTone: "#C68642",
  setPersonPhoto: (url) => set({ personPhotoUrl: url }),
  setAvatar: (preview, mesh) =>
    set({ avatarPreviewUrl: preview, ...(mesh ? { avatarMeshUrl: mesh } : {}) }),
  setMeasurements: (m) => set({ userMeasurements: m }),
  setSkinTone: (hex) => set({ skinTone: hex }),

  // ── UI ────────────────────────────────────────────────────────
  sidebarOpen: false,
  activePose: "front",
  activeViewIndex: 0,
  setSidebarOpen: (v) => set({ sidebarOpen: v }),
  setActivePose: (p) => set({ activePose: p }),
  setActiveViewIndex: (i) => set({ activeViewIndex: i }),

  // ── Derived ───────────────────────────────────────────────────
  totalPrice: () =>
    get().selectedItems.reduce((sum, item) => sum + (item.price || 0), 0),
}));
