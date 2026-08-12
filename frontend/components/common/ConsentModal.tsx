"use client";
import { useState } from "react";
import Link from "next/link";

interface ConsentModalProps {
  open: boolean;
  photoPreviewUrl?: string;
  onAccept: () => void;
  onCancel: () => void;
  loading?: boolean;
}

/**
 * Mandatory gate before any photo is sent to /avatar/create or /wardrobe/upload.
 *
 * Usage pattern:
 *   const [showConsent, setShowConsent] = useState(false);
 *   const [pendingFile, setPendingFile] = useState<File|null>(null);
 *
 *   // when user selects a photo:
 *   setPendingFile(file);
 *   setShowConsent(true);
 *
 *   // on accept:
 *   await fetch(`${BACKEND}/consent/accept`, { method: "POST", body: JSON.stringify({
 *     user_id, photo_url: uploadedUrl
 *   })});
 *   // THEN proceed to call /avatar/create with the photo
 *
 * This component itself does not upload anything — it only records the
 * user's explicit, informed consent. The actual upload + /consent/accept
 * call should happen in the parent's onAccept handler.
 */
export default function ConsentModal({
  open,
  photoPreviewUrl,
  onAccept,
  onCancel,
  loading = false,
}: ConsentModalProps) {
  const [understood, setUnderstood] = useState(false);

  if (!open) return null;

  return (
    <div className="fixed inset-0 z-[100] flex items-center justify-center p-4 bg-black/70 backdrop-blur-sm">
      <div className="glass-panel rounded-2xl max-w-md w-full p-8 ai-glow">
        <div className="flex items-center gap-3 mb-6">
          <div className="w-10 h-10 rounded-full bg-secondary/20 flex items-center justify-center shrink-0">
            <span className="material-symbols-outlined text-secondary">privacy_tip</span>
          </div>
          <h2 className="font-headline-md text-xl text-primary">Before you upload</h2>
        </div>

        {photoPreviewUrl && (
          <div className="w-24 h-24 rounded-xl overflow-hidden mx-auto mb-6 border border-outline-variant/30">
            <img src={photoPreviewUrl} alt="Photo preview" className="w-full h-full object-cover" />
          </div>
        )}

        <div className="space-y-4 text-sm text-on-surface-variant mb-6">
          <p>
            This photo will be sent to our AI processing pipeline to generate your virtual try-on
            avatar. Here's what happens to it:
          </p>
          <ul className="space-y-2">
            <li className="flex gap-2">
              <span className="material-symbols-outlined text-tertiary text-[18px] shrink-0">check_circle</span>
              <span>Used only to generate try-on images of you wearing selected garments</span>
            </li>
            <li className="flex gap-2">
              <span className="material-symbols-outlined text-tertiary text-[18px] shrink-0">check_circle</span>
              <span>Stored securely and never used to train AI models</span>
            </li>
            <li className="flex gap-2">
              <span className="material-symbols-outlined text-tertiary text-[18px] shrink-0">check_circle</span>
              <span>Auto-deleted after 90 days unless saved as your avatar</span>
            </li>
            <li className="flex gap-2">
              <span className="material-symbols-outlined text-tertiary text-[18px] shrink-0">check_circle</span>
              <span>You can delete it anytime from your Profile</span>
            </li>
          </ul>
          <p>
            Read the full{" "}
            <Link href="/privacy" target="_blank" className="text-secondary hover:underline">
              Privacy Policy
            </Link>{" "}
            for details.
          </p>
        </div>

        <label className="flex items-start gap-3 mb-6 cursor-pointer group">
          <input
            type="checkbox"
            checked={understood}
            onChange={(e) => setUnderstood(e.target.checked)}
            className="mt-1 w-4 h-4 rounded border-outline-variant accent-secondary cursor-pointer"
          />
          <span className="text-sm text-on-surface group-hover:text-secondary transition-colors">
            I understand and consent to my photo being processed as described above. I confirm this
            is a photo of myself.
          </span>
        </label>

        <div className="flex gap-3">
          <button
            onClick={onCancel}
            disabled={loading}
            className="flex-1 py-3 border border-outline-variant rounded-xl font-label-caps text-label-caps text-on-surface-variant hover:bg-surface-variant/30 transition-all disabled:opacity-50"
          >
            Cancel
          </button>
          <button
            onClick={onAccept}
            disabled={!understood || loading}
            className="flex-1 py-3 bg-secondary text-on-secondary rounded-xl font-label-caps text-label-caps hover:brightness-110 transition-all disabled:opacity-40 disabled:cursor-not-allowed flex items-center justify-center gap-2"
          >
            {loading ? (
              <span className="w-4 h-4 border-2 border-on-secondary border-t-transparent rounded-full animate-spin" />
            ) : (
              "Accept & Continue"
            )}
          </button>
        </div>
      </div>
    </div>
  );
}
