"use client";
import { useEffect } from "react";
import Link from "next/link";

export default function Error({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  useEffect(() => {
    console.error("Route error:", error);
  }, [error]);

  return (
    <div className="min-h-screen bg-background text-on-surface flex items-center justify-center px-6">
      <div className="max-w-md w-full text-center">
        <div className="w-20 h-20 rounded-full bg-error/10 flex items-center justify-center mx-auto mb-6">
          <span className="material-symbols-outlined text-[40px] text-error">error_outline</span>
        </div>
        <h1 className="font-headline-md text-2xl text-primary mb-3">Something went wrong</h1>
        <p className="font-body-md text-on-surface-variant mb-8">
          This page hit an unexpected error. Your data is safe — try again, or head back home.
        </p>
        <div className="flex flex-col sm:flex-row gap-3 justify-center">
          <button
            onClick={() => reset()}
            className="btn-primary"
          >
            Try Again
          </button>
          <Link href="/">
            <button className="btn-outline w-full">Go Home</button>
          </Link>
        </div>
        {process.env.NODE_ENV === "development" && (
          <pre className="mt-8 text-left text-xs text-on-surface-variant bg-surface-container p-4 rounded-lg overflow-auto max-h-40">
            {error.message}
          </pre>
        )}
      </div>
    </div>
  );
}
