"use client";
import { useCallback } from "react";
import { useDropzone } from "react-dropzone";
import Image from "next/image";
import ConsentModal from "@/components/common/ConsentModal";
import { useAvatar } from "@/hooks/useAvatar";
import type { Measurements } from "@/types";

interface PhotoUploadProps {
  measurements: Measurements;
  onComplete?: () => void;
}

/**
 * Drag-drop full-body photo uploader. Fully wired:
 *   select file → show consent modal → on accept: upload → record consent
 *   → call /avatar/create → update global store.
 *
 * This replaces the previous onboarding Step 1 UI, which only showed a
 * file picker that did nothing on selection.
 */
export default function PhotoUpload({ measurements, onComplete }: PhotoUploadProps) {
  const {
    stage, progress, error, previewUrl, showConsentModal,
    selectFile, confirmConsent, cancelConsent, isProcessing,
  } = useAvatar(measurements);

  const onDrop = useCallback((accepted: File[]) => {
    if (accepted.length > 0) selectFile(accepted[0]);
  }, [selectFile]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { "image/jpeg": [], "image/png": [], "image/webp": [] },
    maxFiles: 1,
    maxSize: 10 * 1024 * 1024,
  });

  const handleAccept = async () => {
    await confirmConsent();
    onComplete?.();
  };

  return (
    <>
      <div
        {...getRootProps()}
        className={`border-2 border-dashed rounded-xl p-12 flex flex-col items-center justify-center transition-colors cursor-pointer h-80 relative overflow-hidden ${
          isDragActive ? "border-secondary bg-secondary/5" : "border-outline-variant hover:border-secondary bg-surface-container-low/30"
        }`}
      >
        <input {...getInputProps()} />

        {previewUrl && stage !== "idle" ? (
          <Image src={previewUrl} alt="Preview" fill className="object-cover" />
        ) : null}

        {!previewUrl && (
          <div className="text-center z-10">
            <span className="material-symbols-outlined text-[64px] text-secondary mb-4 opacity-70">add_a_photo</span>
            <p className="font-label-caps text-on-surface">DRAG OR CLICK TO UPLOAD</p>
            <p className="text-[12px] text-on-surface-variant mt-2 italic">Ensure good lighting and minimal clothing for accuracy</p>
          </div>
        )}

        {isProcessing && (
          <div className="absolute inset-0 bg-background/80 backdrop-blur-sm flex flex-col items-center justify-center z-20">
            <div className="w-12 h-12 border-4 border-secondary border-t-transparent rounded-full animate-spin mb-4" />
            <p className="font-label-caps text-secondary text-sm">
              {stage === "uploading" ? "Uploading photo..." : "Building your avatar..."}
            </p>
            <div className="w-48 h-1 bg-surface-container rounded-full overflow-hidden mt-3">
              <div className="h-full bg-secondary transition-all duration-500" style={{ width: `${progress}%` }} />
            </div>
          </div>
        )}

        {stage === "done" && (
          <div className="absolute top-3 right-3 w-8 h-8 bg-tertiary rounded-full flex items-center justify-center z-20">
            <span className="material-symbols-outlined text-on-tertiary text-[18px]">check</span>
          </div>
        )}
      </div>

      {error && (
        <p className="text-error text-sm mt-3 text-center">{error}</p>
      )}

      <ConsentModal
        open={showConsentModal}
        photoPreviewUrl={previewUrl || undefined}
        onAccept={handleAccept}
        onCancel={cancelConsent}
        loading={isProcessing}
      />
    </>
  );
}
