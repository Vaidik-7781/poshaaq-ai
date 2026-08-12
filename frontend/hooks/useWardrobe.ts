"use client";
import { useCallback, useEffect, useState } from "react";
import { useUser } from "@clerk/nextjs";
import { deleteWardrobeItem, getUserWardrobe } from "@/lib/api";
import type { WardrobeItem } from "@/types";
import toast from "react-hot-toast";

const BACKEND_URL = process.env.NEXT_PUBLIC_BACKEND_URL || "http://localhost:8000";

/**
 * Real wardrobe CRUD hook — replaces the local-only `useState(SAMPLE_ITEMS)`
 * pattern in app/wardrobe/page.tsx. Actually persists uploads to the
 * backend's /wardrobe/upload endpoint and fetches real data on mount.
 */
export function useWardrobe(category?: string) {
  const { user } = useUser();
  const [items, setItems] = useState<WardrobeItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchItems = useCallback(async () => {
    if (!user) {
      setItems([]);
      setLoading(false);
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const r = await getUserWardrobe(user.id, category);
      setItems(r.items);
    } catch (err: any) {
      setError(err?.message || "Failed to load wardrobe");
    } finally {
      setLoading(false);
    }
  }, [user, category]);

  useEffect(() => {
    fetchItems();
  }, [fetchItems]);

  /**
   * Actually uploads a File to POST /wardrobe/upload (multipart).
   * This is the function that was MISSING — the wardrobe page's dropzone
   * onDrop only showed a toast and never called the backend.
   */
  const uploadItem = useCallback(
    async (file: File, opts: { category: string; color?: string; brand?: string; removeBg?: boolean }) => {
      if (!user) {
        toast.error("Please sign in to upload wardrobe items");
        return null;
      }

      setUploading(true);
      const toastId = toast.loading("Uploading and processing...");

      try {
        const formData = new FormData();
        formData.append("file", file);
        formData.append("user_id", user.id);
        formData.append("category", opts.category);
        if (opts.color) formData.append("color", opts.color);
        if (opts.brand) formData.append("brand", opts.brand);
        formData.append("remove_bg", String(opts.removeBg ?? true));

        const res = await fetch(`${BACKEND_URL}/wardrobe/upload`, {
          method: "POST",
          body: formData,
        });

        if (!res.ok) {
          const errBody = await res.json().catch(() => ({}));
          throw new Error(errBody.detail || "Upload failed");
        }

        const data = await res.json();
        toast.success("Item added to wardrobe!", { id: toastId });

        await fetchItems(); // refresh list with real data
        return data;
      } catch (err: any) {
        toast.error(err?.message || "Upload failed", { id: toastId });
        return null;
      } finally {
        setUploading(false);
      }
    },
    [user, fetchItems],
  );

  const removeItem = useCallback(
    async (itemId: string) => {
      if (!user) return;
      const previous = items;
      setItems((cur) => cur.filter((i) => i.id !== itemId)); // optimistic
      try {
        await deleteWardrobeItem(user.id, itemId);
      } catch (err) {
        setItems(previous); // rollback on failure
        toast.error("Failed to delete item");
      }
    },
    [user, items],
  );

  return {
    items,
    loading,
    uploading,
    error,
    uploadItem,
    removeItem,
    refetch: fetchItems,
  };
}
