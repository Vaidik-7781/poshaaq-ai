"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";

const NAV_ITEMS = [
  { href: "/",          icon: "home",         label: "Home" },
  { href: "/catalog",   icon: "explore",      label: "Explore" },
  { href: "/tryon",     icon: "auto_awesome", label: "Try-On", isFab: true },
  { href: "/outfits",   icon: "favorite",     label: "Saved" },
  { href: "/profile",   icon: "person",       label: "Profile" },
];

/**
 * Fixed bottom nav for mobile (<768px). Replaces the fixed right/left
 * sidebars used on desktop, which overflow and overlap content on small
 * screens. Mount this once in the root layout and it self-hides above
 * the md breakpoint via Tailwind's `md:hidden`.
 */
export default function MobileNav() {
  const pathname = usePathname();
  const isActive = (href: string) => (href === "/" ? pathname === "/" : pathname.startsWith(href));

  return (
    <nav className="md:hidden fixed bottom-0 left-0 right-0 z-[60] bg-background/95 backdrop-blur-xl border-t border-white/10 h-16 flex items-center justify-around px-2 safe-area-bottom">
      {NAV_ITEMS.map((item) => {
        const active = isActive(item.href);

        if (item.isFab) {
          return (
            <Link key={item.href} href={item.href} className="flex flex-col items-center -mt-6">
              <div className="w-12 h-12 bg-secondary text-on-secondary rounded-full flex items-center justify-center shadow-lg ai-glow">
                <span className="material-symbols-outlined" style={{ fontVariationSettings: "'FILL' 1" }}>
                  {item.icon}
                </span>
              </div>
            </Link>
          );
        }

        return (
          <Link key={item.href} href={item.href} className="flex flex-col items-center gap-0.5 min-w-[56px]">
            <span
              className={`material-symbols-outlined text-[22px] transition-colors ${active ? "text-secondary" : "text-on-surface-variant"}`}
              style={active ? { fontVariationSettings: "'FILL' 1" } : {}}
            >
              {item.icon}
            </span>
            <span className={`text-[9px] font-label-caps uppercase transition-colors ${active ? "text-secondary" : "text-on-surface-variant"}`}>
              {item.label}
            </span>
          </Link>
        );
      })}
    </nav>
  );
}
