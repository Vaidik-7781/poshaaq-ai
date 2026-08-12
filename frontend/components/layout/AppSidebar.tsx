"use client";
import Link from "next/link";
import Image from "next/image";
import { usePathname } from "next/navigation";
import { useUser } from "@clerk/nextjs";

const LOGO_URL =
  "https://drive.google.com/uc?export=view&id=1Dm-a9-q71JXS2yxoDOAkVDXydEMsNJeH";

const NAV_ITEMS = [
  { href: "/",          icon: "home",           label: "Home" },
  { href: "/tryon",     icon: "auto_awesome",   label: "Virtual Try-On",  filled: true },
  { href: "/wardrobe",  icon: "shelves",        label: "Wardrobe" },
  { href: "/outfits",   icon: "checkroom",      label: "Outfits" },
  { href: "/community", icon: "group",          label: "Community" },
  { href: "/stores",    icon: "storefront",     label: "Stores" },
  { href: "/profile",   icon: "person_outline", label: "Profile" },
];

export default function AppSidebar() {
  const pathname  = usePathname();
  const { user }  = useUser();

  const isActive = (href: string) =>
    href === "/" ? pathname === "/" : pathname.startsWith(href);

  return (
    <aside className="w-72 h-full border-r border-outline-variant/20 flex flex-col p-6 glass-panel z-50">
      {/* Logo */}
      <Link href="/" className="flex items-center gap-3 mb-10 group">
        <div className="relative w-9 h-9 shrink-0">
          <Image src={LOGO_URL} alt="POSHAAQ.AI" fill className="object-contain" unoptimized />
        </div>
        <span className="font-display-lg text-[24px] text-primary tracking-tighter group-hover:text-secondary transition-colors">
          POSHAAQ.AI
        </span>
      </Link>

      {/* Nav */}
      <nav className="flex-1 space-y-1">
        {NAV_ITEMS.map((item) => {
          const active = isActive(item.href);
          return (
            <Link key={item.href} href={item.href}>
              <div className={active ? "nav-link-active" : "nav-link"}>
                <span
                  className="material-symbols-outlined"
                  style={item.filled && active ? { fontVariationSettings: "'FILL' 1" } : {}}
                >
                  {item.icon}
                </span>
                <span className="font-label-caps">{item.label}</span>
              </div>
            </Link>
          );
        })}
      </nav>

      {/* Premium card */}
      <div className="mt-auto space-y-4">
        <div className="bg-secondary-container/30 p-4 rounded-2xl border border-secondary/20 inner-glow">
          <p className="font-label-caps text-secondary text-[10px] mb-2">PREMIUM ACCESS</p>
          <p className="font-body-md text-sm mb-3">Unlock 4K rendering &amp; priority AI styling.</p>
          <button className="w-full py-2 bg-secondary text-on-secondary rounded-lg font-bold text-xs uppercase tracking-widest hover:scale-[1.02] transition-transform">
            Upgrade Now
          </button>
        </div>

        {/* User */}
        {user && (
          <div className="flex items-center gap-3 p-2 bg-surface-container rounded-full">
            <div className="w-10 h-10 rounded-full overflow-hidden border border-secondary/30 shrink-0">
              <Image
                src={user.imageUrl || LOGO_URL}
                alt={user.fullName || "User"}
                width={40}
                height={40}
                className="object-cover"
              />
            </div>
            <div className="flex-1 min-w-0">
              <p className="font-body-md font-semibold truncate text-sm">{user.fullName || "My Account"}</p>
              <p className="font-label-caps text-[10px] text-on-surface-variant">Couture Member</p>
            </div>
            <Link href="/profile">
              <span className="material-symbols-outlined text-on-surface-variant px-2 hover:text-secondary transition-colors">
                more_vert
              </span>
            </Link>
          </div>
        )}
      </div>
    </aside>
  );
}
