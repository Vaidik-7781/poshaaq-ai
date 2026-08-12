import type { Metadata } from "next";
import { ClerkProvider } from "@clerk/nextjs";
import { Toaster } from "react-hot-toast";
import MobileNav from "@/components/layout/MobileNav";
import "./globals.css";

export const metadata: Metadata = {
  title: "POSHAAQ.AI | Digital Couture & AI Stylist",
  description:
    "Try on 44,000+ styles on your personal 3D avatar. AI-driven fit, occasion-ready styling tailored to your unique measurements.",
  keywords: ["virtual try-on", "AI fashion", "3D avatar", "ethnic wear", "Indian fashion"],
  openGraph: {
    title: "POSHAAQ.AI",
    description: "Your Body. Your Style. Digitally Perfected.",
    type: "website",
  },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <ClerkProvider>
      <html lang="en" className="dark">
        <head>
          <link
            rel="preconnect"
            href="https://fonts.googleapis.com"
          />
          <link
            href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700;800&family=Hanken+Grotesk:wght@300;400;500;600&family=JetBrains+Mono:wght@400;500&display=swap"
            rel="stylesheet"
          />
          <link
            href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:wght,FILL@100..700,0..1&display=swap"
            rel="stylesheet"
          />
        </head>
        <body className="bg-background text-on-surface antialiased">
          {children}
          <MobileNav />
          <Toaster
            position="bottom-center"
            toastOptions={{
              style: {
                background: "#1f201e",
                color: "#e3e2e0",
                border: "1px solid rgba(200,198,197,0.1)",
                fontFamily: "JetBrains Mono",
                fontSize: "12px",
                letterSpacing: "0.05em",
              },
            }}
          />
        </body>
      </html>
    </ClerkProvider>
  );
}
