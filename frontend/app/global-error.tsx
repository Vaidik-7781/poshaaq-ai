"use client";
import { useEffect } from "react";

export default function GlobalError({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  useEffect(() => {
    console.error("Global app crash:", error);
  }, [error]);

  return (
    <html lang="en" className="dark">
      <body
        style={{
          background: "#121412",
          color: "#e3e2e0",
          fontFamily: "Hanken Grotesk, sans-serif",
          minHeight: "100vh",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          padding: "24px",
        }}
      >
        <div style={{ maxWidth: 420, textAlign: "center" }}>
          <h1 style={{ fontFamily: "Playfair Display, serif", fontSize: 28, marginBottom: 12 }}>
            POSHAAQ.AI hit a critical error
          </h1>
          <p style={{ color: "#c4c7c7", marginBottom: 24 }}>
            The application failed to load. Please refresh the page. If this keeps happening,
            contact support.
          </p>
          <button
            onClick={() => reset()}
            style={{
              background: "#cabeff",
              color: "#322172",
              border: "none",
              borderRadius: 999,
              padding: "14px 32px",
              fontWeight: 700,
              cursor: "pointer",
            }}
          >
            Reload
          </button>
        </div>
      </body>
    </html>
  );
}
