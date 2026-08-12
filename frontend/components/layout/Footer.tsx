import Link from "next/link";
import Image from "next/image";

const LOGO_URL = "https://drive.google.com/uc?export=view&id=1Dm-a9-q71JXS2yxoDOAkVDXydEMsNJeH";

export default function Footer() {
  return (
    <footer className="w-full bg-surface-container-lowest border-t border-outline-variant/30 py-12">
      <div className="max-w-[1440px] mx-auto px-5 md:px-16 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {/* Brand */}
        <div className="space-y-4">
          <Link href="/" className="flex items-center gap-3">
            <div className="relative w-8 h-8">
              <Image src={LOGO_URL} alt="POSHAAQ.AI" fill className="object-contain" unoptimized />
            </div>
            <span className="font-display-lg text-primary text-[22px] tracking-tighter">POSHAAQ.AI</span>
          </Link>
          <p className="font-body-md text-on-surface-variant text-sm leading-relaxed">
            Defining the next generation of apparel interaction through advanced AI and 3D simulation technology.
          </p>
          <div className="flex gap-4">
            <span className="material-symbols-outlined text-on-surface-variant cursor-pointer hover:text-secondary transition-colors">public</span>
            <span className="material-symbols-outlined text-on-surface-variant cursor-pointer hover:text-secondary transition-colors">share</span>
            <span className="material-symbols-outlined text-on-surface-variant cursor-pointer hover:text-secondary transition-colors">camera</span>
          </div>
        </div>

        {/* Platform */}
        <div>
          <h5 className="font-label-caps text-label-caps text-primary mb-6">Platform</h5>
          <ul className="space-y-3 font-body-md text-on-surface-variant text-sm">
            {["How it Works", "AI Technology", "Virtual Try-On", "API for Retailers"].map((l) => (
              <li key={l}>
                <Link href="#" className="hover:text-tertiary transition-colors">{l}</Link>
              </li>
            ))}
          </ul>
        </div>

        {/* Company */}
        <div>
          <h5 className="font-label-caps text-label-caps text-primary mb-6">Company</h5>
          <ul className="space-y-3 font-body-md text-on-surface-variant text-sm">
            {[
              { label: "Catalog",     href: "/catalog" },
              { label: "Community",   href: "/community" },
              { label: "Stores",      href: "/stores" },
              { label: "Contact",     href: "#" },
            ].map((l) => (
              <li key={l.label}>
                <Link href={l.href} className="hover:text-tertiary transition-colors">{l.label}</Link>
              </li>
            ))}
          </ul>
        </div>

        {/* Newsletter */}
        <div>
          <h5 className="font-label-caps text-label-caps text-primary mb-6">Connect</h5>
          <p className="font-body-md text-on-surface-variant text-sm mb-4">
            Subscribe to our Fashion Forward newsletter.
          </p>
          <div className="flex">
            <input
              className="bg-surface-variant/30 border border-outline-variant rounded-l-lg px-4 py-2 w-full text-on-surface text-sm focus:ring-1 focus:ring-secondary outline-none"
              placeholder="Email"
              type="email"
            />
            <button className="bg-secondary text-on-secondary px-4 rounded-r-lg hover:brightness-110 transition-all">
              <span className="material-symbols-outlined text-[20px]">arrow_forward</span>
            </button>
          </div>
        </div>
      </div>

      {/* Bottom bar */}
      <div className="max-w-[1440px] mx-auto px-5 md:px-16 mt-12 pt-6 border-t border-outline-variant/10 flex flex-col md:flex-row justify-between items-center text-on-surface-variant font-label-caps text-label-caps gap-4">
        <p>© 2024 POSHAAQ.AI | The Future of Digital Couture</p>
        <div className="flex gap-6">
          {["Privacy", "Terms of Service", "AI Ethics", "Cookies"].map((l) => (
            <Link key={l} href="#" className="hover:text-primary transition-colors">{l}</Link>
          ))}
        </div>
      </div>
    </footer>
  );
}
