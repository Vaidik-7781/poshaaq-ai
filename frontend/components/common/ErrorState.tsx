"use client";

interface ErrorStateProps {
  title?: string;
  message?: string;
  onRetry?: () => void;
  icon?: string;
}

/**
 * Reusable inline error/retry UI for failed data fetches within a page
 * (as opposed to app/error.tsx which catches full route crashes).
 * Use this around any fetch that can fail — product lists, try-on results,
 * outfit saves, etc. — instead of letting a failed fetch render nothing
 * or a silent blank section.
 */
export default function ErrorState({
  title = "Something went wrong",
  message = "We couldn't load this. Please try again.",
  onRetry,
  icon = "error_outline",
}: ErrorStateProps) {
  return (
    <div className="flex flex-col items-center justify-center py-16 px-6 text-center">
      <div className="w-16 h-16 rounded-full bg-error/10 flex items-center justify-center mb-4">
        <span className="material-symbols-outlined text-[32px] text-error">{icon}</span>
      </div>
      <h3 className="font-headline-md text-lg text-on-surface mb-2">{title}</h3>
      <p className="font-body-md text-on-surface-variant text-sm mb-6 max-w-sm">{message}</p>
      {onRetry && (
        <button onClick={onRetry} className="btn-outline">
          <span className="material-symbols-outlined text-[18px] mr-2 align-middle">refresh</span>
          Try Again
        </button>
      )}
    </div>
  );
}
