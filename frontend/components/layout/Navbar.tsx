"use client";
import Link from "next/link";
import Image from "next/image";
import { usePathname } from "next/navigation";
import { useState } from "react";
import { UserButton, useUser } from "@clerk/nextjs";

const LOGO_URL =
  "https://drive.google.com/uc?export=view&id=1Dm-a9-q71JXS2yxoDOAkVDXydEMsNJeH";

const NAV_LINKS = [
  { href: "/ethnic",    label: "Indian Wear" },
  { href: "/catalog",   label: "Western Wear" },
  { href: "/catalog?category=accessory", label: "Accessories" },
  { href: "/community", label: "Community" },
  { href: "/stores",    label: "Stores" },
];

export default function Navbar({ variant = "marketing" }: { variant?: "marketing" | "app" }) {
  const pathname  = usePathname();
  const { isSignedIn } = useUser();
  const [searchOpen, setSearchOpen] = useState(false);
  const [q, setQ] = useState("");

  const isActive = (href: string) => pathname === href;

  return (
    <header className="fixed top-0 w-full z-50 bg-background/70 backdrop-blur-xl border-b border-primary/20 shadow-[0px_0px_30px_rgba(182,166,255,0.1)]">
      <nav className="flex justify-between items-center px-5 md:px-16 py-3 w-full max-w-[1440px] mx-auto h-20">

        {/* Logo */}
        <Link href="/" className="flex items-center gap-3 group">
          <div className="relative w-10 h-10 shrink-0">
            <Image
              src={LOGO_URL}
              alt="POSHAAQ.AI Logo"
              fill
              className="object-contain"
              unoptimized
            />
          </div>
          <span className="font-display-lg text-[28px] tracking-tighter text-primary group-hover:text-secondary transition-colors">
            POSHAAQ.AI
          </span>
        </Link>

        {/* Desktop nav links */}
        <div className="hidden md:flex gap-8 items-center">
          {NAV_LINKS.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              className={`font-label-caps text-label-caps transition-colors duration-300 ${
                isActive(link.href)
                  ? "text-secondary border-b-2 border-secondary pb-1"
                  : "text-on-surface-variant hover:text-secondary"
              }`}
            >
              {link.label}
            </Link>
          ))}
        </div>

        {/* Right actions */}
        <div className="flex items-center gap-4">
          {/* Search */}
          <div className={`hidden lg:flex items-center bg-surface-container rounded-full px-4 py-2 border border-outline-variant/30 transition-all ${searchOpen ? "w-56" : "w-40"}`}>
            <span className="material-symbols-outlined text-on-surface-variant mr-2 text-[20px]">search</span>
            <input
              className="bg-transparent border-none focus:ring-0 text-body-md text-on-surface w-full outline-none placeholder:text-on-surface-variant/50"
              placeholder="Search styles..."
              value={q}
              onChange={(e) => setQ(e.target.value)}
              onFocus={() => setSearchOpen(true)}
              onBlur={() => setSearchOpen(false)}
            />
          </div>

          {isSignedIn ? (
            <div className="flex items-center gap-3">
              <Link href="/tryon">
                <button className="hidden md:flex items-center gap-2 bg-secondary text-on-secondary px-4 py-2 rounded-full font-label-caps text-label-caps hover:scale-105 transition-transform ai-glow">
                  <span className="material-symbols-outlined text-[18px]">auto_awesome</span>
                  Try-On
                </button>
              </Link>
              <UserButton
                afterSignOutUrl="/"
                appearance={{
                  elements: {
                    avatarBox: "w-10 h-10 border-2 border-secondary/40 rounded-full",
                  },
                }}
              />
            </div>
          ) : (
            <div className="flex items-center gap-3">
              <Link href="/auth/login" className="font-label-caps text-label-caps text-on-surface-variant hover:text-primary transition-colors">
                Login
              </Link>
              <Link href="/auth/signup">
                <button className="bg-secondary text-on-secondary px-5 py-2 rounded-full font-label-caps text-label-caps hover:scale-105 transition-transform">
                  Sign Up
                </button>
              </Link>
            </div>
          )}
        </div>
      </nav>
    </header>
  );
}
