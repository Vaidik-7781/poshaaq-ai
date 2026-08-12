"use client";
import { useState, useEffect } from "react";
import Image from "next/image";
import Link from "next/link";
import Navbar from "@/components/layout/Navbar";
import Footer from "@/components/layout/Footer";
import { listProducts, searchProducts, getCatalogStats, type CatalogStats } from "@/lib/api";
import { usePoshaaqStore } from "@/store/poshaaqStore";
import type { Product } from "@/types";
import toast from "react-hot-toast";

const OCCASIONS = ["Wedding","Casual","Work","Stylist Favs"];
const SUBCATS: Record<string, string[]> = {
  topwear:    ["All","Shirts","T-Shirts","Hoodies","Jackets"],
  bottomwear: ["All","Jeans","Trousers","Shorts"],
  footwear:   ["All","Sneakers","Formal","Sports"],
  ethnic:     ["All","Saree","Kurta","Lehenga","Sherwani"],
  accessory:  ["All","Watches","Bags","Caps"],
};

export default function CatalogPage() {
  const store = usePoshaaqStore();
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState(false);
  const [category, setCategory] = useState("topwear");
  const [subcat, setSubcat] = useState("All");
  const [q, setQ] = useState("");
  const [page, setPage] = useState(1);
  const [hasMore, setHasMore] = useState(false);
  const [total, setTotal] = useState(0);
  const [occ, setOcc] = useState("Stylist Favs");
  const [shoulder, setShoulder] = useState(42);
  const [waist, setWaist] = useState(32);
  const [stats, setStats] = useState<CatalogStats | null>(null);

  useEffect(() => {
    getCatalogStats().then(setStats).catch(() => setStats(null));
  }, []);

  const CAT_TABS = [
    {id:"topwear",label:"Tops"},
    {id:"bottomwear",label:"Bottoms"},
    {id:"footwear",label:"Shoes"},
    {id:"ethnic",label:"Ethnic"},
    {id:"accessory",label:"Accessories"},
  ];

  const load = async (reset = false) => {
    setLoading(true);
    try {
      const p = reset ? 1 : page;
      const r = q
        ? await searchProducts(q, undefined, p)
        : await listProducts({ category, sub_category: subcat !== "All" ? subcat.toLowerCase() : undefined, page: p, limit: 12 });
      setProducts(reset ? r.products : (prev) => [...prev, ...r.products]);
      setTotal(r.total);
      setHasMore(r.products.length === 12);
      if (reset) setPage(1);
    } catch { setProducts([]); }
    finally { setLoading(false); }
  };

  useEffect(() => { load(true); }, [category, subcat]);
  useEffect(() => { if (q.length > 2) load(true); }, [q]);

  const isSelected = (p: Product) => store.selectedItems.some((i) => i.id === p.id);

  return (
    <div className="bg-background text-on-surface min-h-screen">
      <Navbar />
      <main className="pt-32 pb-20 max-w-[1440px] mx-auto px-5 md:px-16 flex gap-6">

        {/* Sidebar filters */}
        <aside className="hidden lg:flex flex-col w-72 sticky top-32 h-[calc(100vh-160px)] overflow-y-auto pr-4 gap-y-8">
          <div className="flex flex-col gap-2">
            {[["auto_awesome","Stylist AI",true],["accessibility_new","Active Try-ons",false],["favorite","Saved Looks",false],["settings","Settings",false]].map(([icon,label,active])=>(
              <button key={label as string} className={`flex items-center gap-3 p-3 rounded-xl transition-all ${active ? "bg-secondary text-on-secondary font-bold" : "text-on-surface-variant hover:bg-surface-variant/50"}`}>
                <span className="material-symbols-outlined">{icon}</span>
                <span className="font-label-caps text-label-caps">{label}</span>
              </button>
            ))}
          </div>

          <div>
            <h3 className="font-label-caps text-label-caps text-primary mb-4 border-b border-outline-variant/30 pb-2">OCCASION</h3>
            <div className="flex flex-wrap gap-2">
              {OCCASIONS.map((o)=>(
                <span key={o} onClick={()=>setOcc(o)}
                  className={`px-3 py-1 rounded-full border text-[11px] font-label-caps cursor-pointer transition-colors ${occ===o ? "bg-tertiary text-on-tertiary" : "border-outline hover:bg-tertiary/20 hover:text-tertiary"}`}>
                  {o}
                </span>
              ))}
            </div>
          </div>

          <div>
            <h3 className="font-label-caps text-label-caps text-primary mb-4 border-b border-outline-variant/30 pb-2">BODY MEASUREMENTS</h3>
            <div className="space-y-4">
              {[["SHOULDER",shoulder,setShoulder,30,60,"cm"],["WAIST",waist,setWaist,24,48,"in"]].map(([label,val,set,min,max,unit])=>(
                <div key={label as string} className="space-y-2">
                  <div className="flex justify-between font-label-caps text-[10px] text-on-surface-variant">
                    <span>{label}</span><span>{val}{unit}</span>
                  </div>
                  <input type="range" min={min as number} max={max as number} value={val as number}
                    onChange={(e)=>(set as Function)(+e.target.value)} className="w-full" />
                </div>
              ))}
            </div>
          </div>
        </aside>

        {/* Product grid */}
        <section className="flex-1">
          <div className="flex items-baseline justify-between mb-6">
            <h1 className="font-display-lg text-headline-md text-on-surface">Curated Digital Couture</h1>
            <span className="font-label-caps text-label-caps text-on-surface-variant">Showing {total} Results</span>
          </div>

          {/* Search */}
          <div className="relative mb-6">
            <span className="material-symbols-outlined absolute left-4 top-1/2 -translate-y-1/2 text-on-surface-variant">search</span>
            <input value={q} onChange={(e)=>setQ(e.target.value)}
              className="w-full bg-surface-container border border-outline-variant rounded-xl py-3 pl-11 pr-4 font-body-md focus:ring-1 focus:ring-secondary outline-none"
              placeholder="Search catalog..." />
          </div>

          {/* Category tabs */}
          <div className="flex gap-3 overflow-x-auto pb-3 mb-6">
            {CAT_TABS.map((c)=>(
              <button key={c.id} onClick={()=>{ setCategory(c.id); setSubcat("All"); }}
                className={`px-5 py-2 rounded-full font-label-caps text-sm whitespace-nowrap transition-all flex items-center gap-2 ${category===c.id ? "bg-secondary text-on-secondary" : "bg-surface-container-high text-on-surface-variant border border-outline-variant/10 hover:border-secondary/40"}`}>
                {c.label}
                {stats?.by_category?.[c.id] !== undefined && (
                  <span className={`text-[10px] px-1.5 py-0.5 rounded-full ${category===c.id ? "bg-on-secondary/20" : "bg-secondary/10 text-secondary"}`}>
                    {stats.by_category[c.id].toLocaleString()}
                  </span>
                )}
              </button>
            ))}
          </div>

          {/* Sub-category pills */}
          <div className="flex gap-2 overflow-x-auto pb-3 mb-8">
            {(SUBCATS[category]||[]).map((s)=>(
              <button key={s} onClick={()=>setSubcat(s)}
                className={`px-4 py-1.5 rounded-full text-[11px] font-label-caps whitespace-nowrap transition-all ${subcat===s ? "bg-tertiary/20 text-tertiary border border-tertiary/40" : "border border-outline-variant/20 text-on-surface-variant hover:border-secondary/30"}`}>
                {s}
              </button>
            ))}
          </div>

          {loading && products.length === 0 ? (
            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
              {[...Array(6)].map((_,i)=>(
                <div key={i} className="rounded-xl overflow-hidden">
                  <div className="aspect-[4/5] bg-surface-container animate-pulse rounded-xl" />
                  <div className="p-4 space-y-2">
                    <div className="h-3 bg-surface-container animate-pulse rounded w-3/4" />
                    <div className="h-3 bg-surface-container animate-pulse rounded w-1/2" />
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
              {products.map((p)=>{
                const selected = isSelected(p);
                return (
                  <div key={p.id} className="product-card cursor-pointer" onClick={()=>{ store.toggleItem(p); toast.success(selected ? "Removed from outfit" : "Added to outfit"); }}>
                    <div className="aspect-[4/5] relative overflow-hidden">
                      <Image src={p.image_url} alt={p.name} fill className="object-cover transition-transform duration-700 group-hover:scale-110" />
                      {selected && <div className="absolute inset-0 bg-secondary/10 border-2 border-secondary rounded-xl" />}
                      {p.source_label && (
                        <div className="absolute top-4 right-4 glass-panel px-3 py-1.5 rounded-full border border-white/10 flex items-center gap-2">
                          <span className="material-symbols-outlined text-secondary text-[14px]">verified</span>
                          <span className="font-label-caps text-[10px] text-on-surface">{p.source_label}</span>
                        </div>
                      )}
                    </div>
                    <div className="p-6 flex flex-col gap-4">
                      <div className="flex justify-between items-start">
                        <div>
                          <p className="font-label-caps text-[10px] text-on-tertiary-container mb-1 uppercase">{p.category} • {p.sub_category}</p>
                          <h3 className="font-headline-md text-body-lg text-on-surface">{p.name}</h3>
                        </div>
                        <span className="font-label-caps text-secondary">₹{p.price?.toLocaleString()}</span>
                      </div>
                      <Link href="/tryon" onClick={(e)=>e.stopPropagation()}>
                        <button className="w-full py-3 bg-secondary text-on-secondary font-label-caps text-[11px] rounded-lg hover:brightness-110 transition-all flex items-center justify-center gap-2 active:scale-95">
                          <span className="material-symbols-outlined text-[18px]">accessibility_new</span>TRY ON VIRTUALLY
                        </button>
                      </Link>
                    </div>
                  </div>
                );
              })}
            </div>
          )}

          {hasMore && (
            <div className="flex justify-center mt-12">
              <button onClick={()=>{ setPage(page+1); load(); }} className="btn-outline">
                {loading ? "Loading..." : "Load More"}
              </button>
            </div>
          )}
        </section>
      </main>

      <div className="fixed bottom-8 left-1/2 -translate-x-1/2 z-40">
        <Link href="/tryon">
          <button className="px-8 py-4 bg-gradient-to-r from-surface-container-high to-secondary text-on-secondary rounded-full font-label-caps shadow-2xl flex items-center gap-3 hover:scale-105 active:scale-95 transition-all">
            <span className="material-symbols-outlined">auto_fix</span>OPEN VIRTUAL TRY-ON
          </button>
        </Link>
      </div>
      <Footer />
    </div>
  );
}
