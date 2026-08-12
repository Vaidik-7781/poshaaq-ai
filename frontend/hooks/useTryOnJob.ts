"use client";
import { useCallback, useState } from "react";
import {
  pollJobUntilComplete,
  submitChainTryOnJob,
  submitSingleTryOnJob,
  type JobResponse,
} from "@/lib/api";
import { usePoshaaqStore } from "@/store/poshaaqStore";
import toast from "react-hot-toast";

interface TryOnJobState {
  isSubmitting: boolean;
  progress: number;
  statusLabel: string;
}

const PROGRESS_LABELS: Record<number, string> = {
  10: "Analyzing your photo...",
  30: "Mapping garment to body...",
  60: "Rendering fabric details...",
  90: "Finalizing your look...",
};

/**
 * Hook wrapping the async job pattern for try-on.
 * Use this instead of calling singleTryOn/chainTryOn directly — those
 * block for 20-100s on the original request. This submits a job and
 * polls, giving the UI a chance to show real progress instead of a
 * single frozen spinner.
 */
export function useTryOnJob() {
  const store = usePoshaaqStore();
  const [state, setState] = useState<TryOnJobState>({
    isSubmitting: false,
    progress: 0,
    statusLabel: "",
  });

  const runSingle = useCallback(
    async (personUrl: string, garmentUrl: string, category: string, pose = "front") => {
      setState({ isSubmitting: true, progress: 0, statusLabel: "Submitting..." });
      store.setIsGenerating(true);

      try {
        const submitted = await submitSingleTryOnJob(personUrl, garmentUrl, category, pose);

        if (submitted.cached && submitted.result) {
          store.setTryOnResult(submitted.result.result_image_url);
          toast.success("Look generated! (cached)");
          return submitted.result.result_image_url as string;
        }

        if (!submitted.job_id) throw new Error("No job_id returned");

        const finalJob = await pollJobUntilComplete(submitted.job_id, (job) => {
          const progress = job.progress ?? 0;
          const labelKey = Object.keys(PROGRESS_LABELS)
            .map(Number)
            .filter((k) => k <= progress)
            .pop();
          setState({
            isSubmitting: true,
            progress,
            statusLabel: labelKey ? PROGRESS_LABELS[labelKey] : "Processing...",
          });
        });

        if (finalJob.status === "failed") {
          throw new Error(finalJob.error || "Try-on generation failed");
        }

        const resultUrl = finalJob.result?.result_image_url;
        if (!resultUrl) throw new Error("No result image returned");

        store.setTryOnResult(resultUrl);
        toast.success("Look generated!");
        return resultUrl as string;
      } catch (err: any) {
        toast.error(err?.message || "Try-on failed. Please try again.");
        throw err;
      } finally {
        setState({ isSubmitting: false, progress: 0, statusLabel: "" });
        store.setIsGenerating(false);
      }
    },
    [store],
  );

  const runChain = useCallback(
    async (
      personUrl: string,
      garments: { garment_image_url: string; category: string }[],
      pose = "front",
      userId?: string,
    ) => {
      setState({ isSubmitting: true, progress: 0, statusLabel: "Submitting outfit..." });
      store.setIsGenerating(true);

      try {
        const submitted = await submitChainTryOnJob(personUrl, garments, pose, userId);
        if (!submitted.job_id) throw new Error("No job_id returned");

        const finalJob = await pollJobUntilComplete(submitted.job_id, (job) => {
          const progress = job.progress ?? 0;
          setState({
            isSubmitting: true,
            progress,
            statusLabel: `Layering garment ${Math.ceil((progress / 100) * garments.length)} of ${garments.length}...`,
          });
        });

        if (finalJob.status === "failed") {
          throw new Error(finalJob.error || "Outfit generation failed");
        }

        const resultUrl = finalJob.result?.final_image_url;
        if (!resultUrl) throw new Error("No result image returned");

        store.setTryOnResult(resultUrl);
        toast.success("Outfit generated!");
        return resultUrl as string;
      } catch (err: any) {
        toast.error(err?.message || "Outfit generation failed. Please try again.");
        throw err;
      } finally {
        setState({ isSubmitting: false, progress: 0, statusLabel: "" });
        store.setIsGenerating(false);
      }
    },
    [store],
  );

  return { ...state, runSingle, runChain };
}
