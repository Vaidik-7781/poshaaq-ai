"use client";
import { useCallback, useState } from "react";
import { useUser } from "@clerk/nextjs";
import { acceptConsent, createAvatar } from "@/lib/api";
import { usePoshaaqStore } from "@/store/poshaaqStore";
import type { Measurements } from "@/types";
import toast from "react-hot-toast";

type AvatarStage = "idle" | "awaiting_consent" | "uploading" | "processing" | "done" | "error";

interface AvatarState {
  stage: AvatarStage;
  progress: number;
  error: string | null;
}

const BACKEND_URL = process.env.NEXT_PUBLIC_BACKEND_URL || "http://localhost:8000";

/**
 * Hook for the full avatar-creation flow: upload photo → record consent →
 * call /avatar/create → store result. This is the hook that was MISSING
 * from onboarding's PhotoUpload step — wire it in there instead of the
 * previous no-op upload UI.
 *
 * Usage:
 *   const { stage, progress, pendingFile, selectFile, showConsentModal,
 *           confirmConsent, cancelConsent, error } = useAvatar(measurements);
 */
export function useAvatar(measurements: Measurements) {
  const { user } = useUser();
  const store = usePoshaaqStore();
  const [state, setState] = useState<AvatarState>({ stage: "idle", progress: 0, error: null });
  const [pendingFile, setPendingFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [showConsentModal, setShowConsentModal] = useState(false);

  /** Step 1: user picks a file — show preview + consent modal, don't upload yet */
  const selectFile = useCallback((file: File) => {
    setPendingFile(file);
    setPreviewUrl(URL.createObjectURL(file));
    setShowConsentModal(true);
    setState({ stage: "awaiting_consent", progress: 0, error: null });
  }, []);

  const cancelConsent = useCallback(() => {
    setShowConsentModal(false);
    setPendingFile(null);
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setPreviewUrl(null);
    setState({ stage: "idle", progress: 0, error: null });
  }, [previewUrl]);

  /** Step 2: user accepts consent — actually upload + create avatar */
  const confirmConsent = useCallback(async () => {
    if (!pendingFile || !user) {
      toast.error("Please sign in to create your avatar");
      return;
    }

    setShowConsentModal(false);
    setState({ stage: "uploading", progress: 10, error: null });

    try {
      // 1. Upload raw photo file directly to backend (or Supabase) to get a URL
      const formData = new FormData();
      formData.append("file", pendingFile);
      formData.append("user_id", user.id);
      formData.append("category", "person_photo");

      const uploadRes = await fetch(`${BACKEND_URL}/wardrobe/upload`, {
        method: "POST",
        body: formData,
      });
      if (!uploadRes.ok) throw new Error("Photo upload failed");
      const uploadData = await uploadRes.json();
      const photoUrl: string = uploadData.image_url;

      setState({ stage: "uploading", progress: 35, error: null });

      // 2. Record consent NOW that we have a real stored URL
      await acceptConsent(user.id, photoUrl);

      setState({ stage: "processing", progress: 50, error: null });
      store.setPersonPhoto(photoUrl);

      // 3. Call /avatar/create — this is the call that was previously NEVER made
      const avatar = await createAvatar(photoUrl, measurements, user.id);

      setState({ stage: "processing", progress: 90, error: null });
      store.setAvatar(avatar.preview_image_url || photoUrl, avatar.mesh_url);
      if (avatar.measurements) store.setMeasurements(avatar.measurements);
      if (avatar.skin_tone) store.setSkinTone(avatar.skin_tone);

      setState({ stage: "done", progress: 100, error: null });
      toast.success("Avatar created!");
      return avatar;
    } catch (err: any) {
      const message = err?.message || "Avatar creation failed";
      setState({ stage: "error", progress: 0, error: message });
      toast.error(message);
      throw err;
    } finally {
      setPendingFile(null);
      if (previewUrl) URL.revokeObjectURL(previewUrl);
    }
  }, [pendingFile, user, measurements, store, previewUrl]);

  const reset = useCallback(() => {
    setState({ stage: "idle", progress: 0, error: null });
    setPendingFile(null);
    setPreviewUrl(null);
    setShowConsentModal(false);
  }, []);

  return {
    stage: state.stage,
    progress: state.progress,
    error: state.error,
    previewUrl,
    showConsentModal,
    selectFile,
    confirmConsent,
    cancelConsent,
    reset,
    isProcessing: state.stage === "uploading" || state.stage === "processing",
  };
}
