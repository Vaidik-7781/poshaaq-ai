import Link from "next/link";
import Image from "next/image";
import Navbar from "@/components/layout/Navbar";
import Footer from "@/components/layout/Footer";

const EDITORIAL = [
  { tag: "INDIAN HERITAGE", name: "Emerald Zari Silk",    price: "₹24,999", img: "https://lh3.googleusercontent.com/aida-public/AB6AXuDXvKwGuuzROtUyD9PrRl84e5tz9LZJV4RQUTyewoHF52HmWslHS8lXKEywfCzLTFLUfupo47fmHqd1rLvGmNssZIlpr1S3do2nzQ3szr8nLo9eaf0OCqHCenEvDgnhiVNa6jb4cJLpKef4kOEC_PKWMhxwzhBPSkZ5Kvcj5kquk956OkHnxyYpH2s7BY-ITfQ3gkfMbWWmRNANMNZMHp8wbGwkDsHP-EpZZ2xKg-XhC7xR5JlB7bpSpSBq7tJw9p9BfCA4jQNmsSAS" },
  { tag: "WESTERN LUXE",    name: "Architectural Blazer", price: "₹12,500", img: "https://lh3.googleusercontent.com/aida-public/AB6AXuCMcXlX3RpabAH6ao8F5GDj0I5mp6bRpgSq3wTBQH5DCOvxCZadVVlICnTWLKbi3s31F5Xxgxbp97cLy4z5nVjFTzZ2ww7OTH-UA5LX7L2Vq0CXQCVxrmIENKhhpxwbVdd3UfRAkVxVpEVHq_uYC1cC1_wbiVXb5CqrF9kSZxwN9QjicbTXEe7gFN5K9ov45Cai7YgxdjjOfzs6G51N6tiq5MKVHDhl2SMXDS1YpI0ocp108L8T8US6K81CszhSpHFaU-Tgt_-JIawu" },
  { tag: "BRIDAL EDIT",     name: "Moonlight Lehenga",    price: "₹89,000", img: "https://lh3.googleusercontent.com/aida-public/AB6AXuCs68RaWuVqpW001XpAW-9rdMqij_OCZ5vGcuiOLsTz5BsiAegFhZXWm_pkhasJXrDTOFkx4C-3Q5Oe-1-yyBwB4Df_mcbLV73KDXWVhZ8P7j1XLGM8QJpcefbYbGK88onAJqdaU0wJmd4rGrw16tb4Esen39ALYVQhJ_4iRWUoOOxh_qE-gpRjuK2y3iLvjnIVNwKo0o3zmeKmvh3e6JwT9Tvh0sb7axmo_uBQmfWwSHE4bylrOCvo2ziytEo_c4PRURZ1PmFP1ywD" },
  { tag: "ACCESSORIES",     name: "Titanium Series 01",   price: "₹8,900",  img: "https://lh3.googleusercontent.com/aida-public/AB6AXuC0_qBn0RVOhf-v4RUrWwSxnDDYvEYr-4Zq0vTJUKaZd3EVINeQ3vSN8TDQMsp9QOwMQ3ZMiCorEgzTIulMovEvbMN1ynlI1zMvwCmF11ijBCSWsJqvYQew7pVjsjBQS27xRFvOob90cbm0nbYCY3nkwyTNmT11BQGOWSCueVv-EnK-6Azccg1PePJKtmQkV6YGTWfk2f5zAAOHFnTgKY4hG1xfVtCsBzxYLT-edy6JCbMlRDpujwHiB6pduKvKCWMhqi3Jp0IZHZro" },
];

export default function HomePage() {
  return (
    <div className="min-h-screen bg-background">
      <Navbar />

      {/* ── Hero ── */}
      <section className="relative min-h-[921px] flex items-center overflow-hidden">
        <div className="absolute inset-0 z-0">
          <div className="absolute inset-0 bg-gradient-to-r from-background via-background/40 to-transparent z-10" />
          <div
            className="absolute inset-0 bg-cover bg-center"
            style={{ backgroundImage: "url('https://lh3.googleusercontent.com/aida-public/AB6AXuC6sVCGpX7KXeFdL2BM9vYjf2nN2dWrIn9l-0AUM-BA6ohb8SS0sDNfjggwAv4doIvDGpzrO26DPjNHX9Hs8UUBgnGAVW8TtA3AdTrXEy7z5Ak5wGiX9h4yNnoK-aP--jg5m2-xaLhIC-s8TWrU7eTsJ9xYdovm-HNiFbsVLJMZJ5JJB3EAGvVvaI0KUuZOF8McyetTFDYt7XXKnvmAMM150HKO90dSh4ZUSRe3Li3hbdyVak-TgCiwpecRBlnHHYBYf6DNw68gOS53')" }}
          />
          <div
            className="absolute inset-0 bg-cover bg-center opacity-40 mix-blend-screen"
            style={{
              backgroundImage: "url('https://lh3.googleusercontent.com/aida-public/AB6AXuB7DJGu3QBxamWXV3d40G0joofw0pVbpM1VpjFI4r2qBdsRFCmIBZXe9DjaWgMRV3bRVhwvqZXEN_OsiuSeeW9_22UU0GpugavooCwupdqZCSeKkdC3TvSzz0sQXNAsXCQ2UQrNXc4E9_94abvaTt8vd-RCsr7jtUoTbSl4dXRqwK19lDcRcFyyYo1hKRrshhaygxQ5Ah4jCHfUmpqDqX-OCv9DniUWGaXj0SuU8UKKLFdX0wazVvW2RXLgAitCtp7s0XDYSz7yjM2z')",
              maskImage: "linear-gradient(to right, black 50%, transparent 100%)",
            }}
          />
        </div>

        <div className="relative z-20 max-w-[1440px] mx-auto px-5 md:px-16 w-full">
          <div className="max-w-2xl">
            <div className="inline-block px-4 py-1 rounded-full border border-secondary/30 bg-secondary/10 text-secondary font-label-caps text-label-caps mb-6">
              The Future of Digital Couture
            </div>
            <h1 className="font-display-lg text-[40px] md:text-[64px] text-on-surface mb-6 leading-tight">
              Your Body, Your Style,{" "}
              <span className="text-secondary italic">Digitally Perfected.</span>
            </h1>
            <p className="font-body-lg text-on-surface-variant mb-10 max-w-lg">
              Try on 44,000+ styles on your personal 3D avatar. AI-driven fit,
              occasion-ready styling tailored to your unique measurements.
            </p>
            <div className="flex flex-col sm:flex-row gap-4">
              <Link href="/onboarding">
                <button className="btn-primary text-lg">Build Your Avatar</button>
              </Link>
              <Link href="/catalog">
                <button className="btn-outline text-lg">Explore Catalog</button>
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* ── Stats ── */}
      <section className="py-16 bg-surface-container-lowest">
        <div className="max-w-[1440px] mx-auto px-5 md:px-16 grid grid-cols-2 md:grid-cols-4 gap-8 text-center">
          {[["98%","FIT ACCURACY"],["1.2M+","TRY-ONS COMPLETED"],["500+","LUXURY BRANDS"],["<2s","RENDER LATENCY"]].map(([v,l]) => (
            <div key={l}>
              <div className="font-display-lg text-[32px] text-secondary">{v}</div>
              <div className="font-label-caps text-label-caps text-on-surface-variant">{l}</div>
            </div>
          ))}
        </div>
      </section>

      {/* ── Science of Fit ── */}
      <section className="py-24 bg-surface-container-lowest relative overflow-hidden">
        <div className="max-w-[1440px] mx-auto px-5 md:px-16 relative z-10">
          <div className="text-center max-w-3xl mx-auto mb-20">
            <h2 className="font-headline-md text-headline-md text-primary mb-4">The Science of Fit</h2>
            <p className="font-body-lg text-on-surface-variant">
              We utilize millimeter-precise volumetric scanning and neural cloth simulation to ensure your virtual try-on feels exactly like the real thing.
            </p>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {[
              { icon: "3d_rotation", title: "Volumetric Accuracy", desc: "Our AI maps 140+ body checkpoints to create a mathematically identical twin of your physique." },
              { icon: "texture",     title: "Fabric Physics",      desc: "Experience how silk drapes or heavy velvet flows. We simulate the weight and weave of every garment." },
              { icon: "data_thresholding", title: "Size Intelligence", desc: "No more 'S, M, L' guesswork. Our engine recommends the exact fit across global brands." },
            ].map((f) => (
              <div key={f.title} className="glass-panel p-10 rounded-3xl hover:border-secondary/50 transition-all">
                <span className="material-symbols-outlined text-4xl text-secondary mb-6 block">{f.icon}</span>
                <h3 className="font-headline-md text-2xl text-on-surface mb-4">{f.title}</h3>
                <p className="font-body-md text-on-surface-variant">{f.desc}</p>
              </div>
            ))}
          </div>
        </div>
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[800px] h-[800px] bg-secondary/5 blur-[120px] pointer-events-none" />
      </section>

      {/* ── AI Stylist section ── */}
      <section className="py-24 bg-surface relative overflow-hidden">
        <div className="max-w-[1440px] mx-auto px-5 md:px-16 flex flex-col lg:flex-row items-center gap-20">
          <div className="w-full lg:w-1/2">
            <div className="relative aspect-[4/5] rounded-[40px] overflow-hidden">
              <Image
                src="https://lh3.googleusercontent.com/aida-public/AB6AXuAcmCbN6PSfpyxp_xhmMHM9qlqa1u1ZFGgkXGMT3TcL3uARKpKIyk7ws_dvQcsss5PDuOuTns4bU6Cr8zO4AX9dGW-L8N9tJhaU_j-BvOZwE4hCuG_a5woEW-Nz94pVmWaxd-JVWdX4VQN-Q9VA0_U9QONakwp6lS8f2CUR0vH9vLL9Chy67gZF3j5owLdcBC-fpKKdl18wId_pw9pOucQK1r0EP2ZplCMbJXF7VeP8n7uvjpAJjiZpIkjG0kJjyss65EQI_dDXAZnI"
                alt="AI Stylist"
                fill
                className="object-cover"
              />
              <div className="absolute inset-0 bg-gradient-to-t from-background via-transparent to-transparent" />
              <div className="absolute bottom-10 left-10 right-10 flex flex-wrap gap-3">
                {["Silk Blend","Cocktail Event","Midnight Navy"].map((tag) => (
                  <div key={tag} className="glass-panel px-4 py-2 rounded-full text-label-caps text-secondary border border-secondary/40">{tag}</div>
                ))}
              </div>
            </div>
          </div>
          <div className="w-full lg:w-1/2">
            <h2 className="font-headline-md text-[48px] text-on-surface leading-tight mb-8">
              Meet Your <span className="text-tertiary">AI Stylist.</span><br />Curated for You.
            </h2>
            <p className="font-body-lg text-on-surface-variant mb-10">
              Poshaaq's suggestion engine analyzes your skin tone, body type, and the occasion context to present outfits that don't just fit—they flatter.
            </p>
            <ul className="space-y-6 mb-10">
              {[
                { icon: "auto_fix_high", title: "Occasion Contextualizing", desc: "Differentiate between Sangeet elegance and boardroom authority instantly." },
                { icon: "palette",       title: "Color Harmony Analysis",   desc: "Neural networks find the shades that bring out your natural features." },
              ].map((f) => (
                <li key={f.title} className="flex items-start gap-4">
                  <div className="w-10 h-10 rounded-full bg-tertiary/10 flex items-center justify-center shrink-0">
                    <span className="material-symbols-outlined text-tertiary">{f.icon}</span>
                  </div>
                  <div>
                    <h4 className="font-body-lg font-bold text-on-surface">{f.title}</h4>
                    <p className="font-body-md text-on-surface-variant">{f.desc}</p>
                  </div>
                </li>
              ))}
            </ul>
            <Link href="/stylist">
              <button className="flex items-center gap-2 text-tertiary font-bold hover:underline">
                Learn how the engine works <span className="material-symbols-outlined">arrow_forward</span>
              </button>
            </Link>
          </div>
        </div>
      </section>

      {/* ── Editorial Edit ── */}
      <section className="py-24 bg-surface-container-lowest">
        <div className="max-w-[1440px] mx-auto px-5 md:px-16">
          <div className="flex justify-between items-end mb-16">
            <div>
              <h2 className="font-headline-md text-headline-md text-on-surface">The Editorial Edit</h2>
              <p className="font-body-md text-on-surface-variant mt-2">Handpicked for the current season.</p>
            </div>
            <Link href="/catalog">
              <button className="text-secondary hover:underline font-label-caps text-xs">View All</button>
            </Link>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {EDITORIAL.map((item) => (
              <Link href="/catalog" key={item.name}>
                <div className="group cursor-pointer">
                  <div className="aspect-[3/4] rounded-2xl overflow-hidden mb-6 relative">
                    <Image
                      src={item.img}
                      alt={item.name}
                      fill
                      className="object-cover group-hover:scale-105 transition-transform duration-700"
                    />
                    <div className="absolute top-4 right-4 glass-panel p-2 rounded-full text-primary">
                      <span className="material-symbols-outlined">favorite</span>
                    </div>
                  </div>
                  <p className="font-label-caps text-label-caps text-secondary mb-1">{item.tag}</p>
                  <h4 className="font-headline-md text-xl text-on-surface mb-2">{item.name}</h4>
                  <p className="font-body-md text-on-surface-variant">{item.price}</p>
                </div>
              </Link>
            ))}
          </div>
        </div>
      </section>

      {/* ── CTA ── */}
      <section className="py-32 bg-secondary/5 border-y border-outline-variant/10 relative">
        <div className="max-w-[1440px] mx-auto px-5 md:px-16 text-center relative z-10">
          <h2 className="font-display-lg text-[56px] text-on-surface mb-8 tracking-tight">
            Ready for your <span className="italic text-secondary">digital twin?</span>
          </h2>
          <p className="font-body-lg text-on-surface-variant mb-12 max-w-2xl mx-auto">
            Join 50,000+ fashion enthusiasts who have already perfected their style using Poshaaq.AI.
          </p>
          <Link href="/onboarding">
            <button className="btn-primary text-xl">Start Scanning Now</button>
          </Link>
        </div>
        <div className="absolute left-0 bottom-0 w-64 h-64 bg-tertiary/10 blur-[100px] rounded-full" />
        <div className="absolute right-0 top-0 w-64 h-64 bg-secondary/10 blur-[100px] rounded-full" />
      </section>

      <Footer />
    </div>
  );
}
