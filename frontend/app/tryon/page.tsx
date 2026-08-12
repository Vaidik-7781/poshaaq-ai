"use client";
import { useState, useEffect } from "react";
import { useUser } from "@clerk/nextjs";
import Image from "next/image";
import AppSidebar from "@/components/layout/AppSidebar";
import { usePoshaaqStore } from "@/store/poshaaqStore";
import { listProducts } from "@/lib/api";
import { useTryOnJob } from "@/hooks/useTryOnJob";
import type { Product } from "@/types";
import toast from "react-hot-toast";

const CATEGORIES = ["Tops","Bottoms","Shoes","Ethnic","Accessories"];
const OCCASIONS = [
  { id:"college",   label:"College Look",  sub:"Casual" },
  { id:"date_night",label:"Date Night",    sub:"Smart Casual" },
  { id:"wedding",   label:"Wedding",       sub:"Ethnic" },
  { id:"gym",       label:"Gym Ready",     sub:"Athletic" },
];
const POSES = ["front","back","left","right","closeup"] as const;

export default function TryOnPage() {
  const { user } = useUser();
  const store = usePoshaaqStore();
  const [products, setProducts] = useState<Product[]>([]);
  const [gender, setGender] = useState("MEN");
  const [activeCategory, setActiveCategory] = useState("Tops");
  const [activeViewIdx, setActiveViewIdx] = useState(0);
  const [loadingProducts, setLoadingProducts] = useState(false);

  const catMap: Record<string,string> = {
    Tops:"topwear", Bottoms:"bottomwear", Shoes:"footwear",
    Ethnic:"ethnic", Accessories:"accessory",
  };

  useEffect(() => {
    (async () => {
      setLoadingProducts(true);
      try {
        const r = await listProducts({ category: catMap[activeCategory], gender: gender.toLowerCase(), limit: 12 });
        setProducts(r.products);
      } catch { setProducts([]); }
      finally { setLoadingProducts(false); }
    })();
  }, [activeCategory, gender]);

  const tryOnJob = useTryOnJob();

  const handleTryOn = async () => {
    if (!store.selectedItems.length) { toast.error("Select at least one garment"); return; }
    if (!store.personPhotoUrl) { toast.error("Upload your photo first in Onboarding or Profile"); return; }

    const garments = store.selectedItems.map((i) => ({ garment_image_url: i.image_url, category: i.category }));

    try {
      if (garments.length === 1) {
        await tryOnJob.runSingle(store.personPhotoUrl, garments[0].garment_image_url, garments[0].category);
      } else {
        await tryOnJob.runChain(store.personPhotoUrl, garments, "front", user?.id);
      }
    } catch {
      // toast already shown inside the hook
    }
  };

  const totalPrice = store.selectedItems.reduce((s,i) => s + (i.price||0), 0);

  return (
    <div className="bg-background text-on-surface h-screen flex overflow-hidden">
      {/* Left sidebar */}
      <AppSidebar />

      {/* Catalog panel */}
      <main className="w-[480px] h-full flex flex-col border-r border-outline-variant/20 bg-surface-container-lowest z-40">
        <div className="p-6 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="font-headline-md text-2xl">Catalog</h2>
            <div className="flex bg-surface-container rounded-full p-1 border border-outline-variant/30">
              {["MEN","WOMEN"].map((g)=>(
                <button key={g} onClick={()=>setGender(g)}
                  className={`px-4 py-1 text-xs font-label-caps rounded-full transition-all ${gender===g ? "bg-secondary text-on-secondary" : "text-on-surface-variant"}`}>{g}</button>
              ))}
            </div>
          </div>
          <div className="relative">
            <span className="material-symbols-outlined absolute left-3 top-1/2 -translate-y-1/2 text-on-surface-variant text-sm">search</span>
            <input className="w-full bg-surface-container-high border-none rounded-xl py-3 pl-10 pr-4 font-body-md text-sm focus:ring-1 focus:ring-secondary/50 placeholder:text-on-surface-variant/50 outline-none" placeholder="Search digital couture..." />
          </div>
          <div className="flex gap-2 overflow-x-auto pb-2 no-scrollbar">
            {CATEGORIES.map((cat)=>(
              <button key={cat} onClick={()=>setActiveCategory(cat)}
                className={`flex-shrink-0 px-4 py-2 rounded-full text-xs font-label-caps transition-all ${activeCategory===cat ? "bg-secondary text-on-secondary" : "bg-surface-container-high text-on-surface-variant border border-outline-variant/10 hover:border-secondary/40"}`}>
                {cat}
              </button>
            ))}
          </div>
        </div>
        <div className="flex-1 overflow-y-auto px-6 pb-6">
          {loadingProducts ? (
            <div className="grid grid-cols-2 gap-4">
              {[...Array(6)].map((_,i) => (
                <div key={i} className="aspect-[3/4] rounded-2xl bg-surface-container-high animate-pulse" />
              ))}
            </div>
          ) : (
            <div className="grid grid-cols-2 gap-4">
              {products.map((p) => {
                const selected = store.selectedItems.some((i)=>i.id===p.id);
                return (
                  <div key={p.id} onClick={()=>store.toggleItem(p)}
                    className={`product-card cursor-pointer ${selected ? "ring-2 ring-secondary" : ""}`}>
                    <div className="aspect-[3/4] relative overflow-hidden">
                      <Image src={p.image_url} alt={p.name} fill className="object-cover hover:scale-105 transition-transform duration-500" />
                      {selected && (
                        <div className="absolute top-3 right-3 w-6 h-6 bg-secondary rounded-full flex items-center justify-center">
                          <span className="material-symbols-outlined text-on-secondary text-[14px]">check</span>
                        </div>
                      )}
                      <div className="absolute top-3 left-3 w-8 h-8 rounded-full glass-panel flex items-center justify-center">
                        <span className="material-symbols-outlined text-on-surface-variant text-[18px]">favorite</span>
                      </div>
                    </div>
                    <div className="p-3">
                      <p className="font-body-md font-medium text-sm truncate">{p.name}</p>
                      <p className="font-label-caps text-secondary text-xs">₹{p.price?.toLocaleString()}</p>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      </main>

      {/* Center viewport */}
      <section className="flex-1 relative flex flex-col overflow-hidden bg-[#0d0f0d]">
        {/* Top bar */}
        <div className="absolute top-0 left-0 right-0 p-8 flex justify-between items-center z-30 pointer-events-none">
          <div className="pointer-events-auto glass-panel px-6 py-3 rounded-2xl flex items-center gap-4">
            <span className="w-2 h-2 rounded-full bg-secondary ai-glow animate-pulse" />
            <span className="font-label-caps text-xs tracking-widest text-on-surface">LIVE ENGINE v4.2</span>
          </div>
          <div className="flex gap-4 pointer-events-auto">
            {["bookmark","share","favorite"].map((icon)=>(
              <button key={icon} className="w-12 h-12 glass-panel rounded-full flex items-center justify-center hover:bg-secondary/20 transition-all">
                <span className="material-symbols-outlined">{icon}</span>
              </button>
            ))}
          </div>
        </div>

        {/* Avatar area */}
        <div className="flex-1 relative flex items-center justify-center overflow-hidden">
          {store.isGenerating ? (
            <div className="flex flex-col items-center gap-6 max-w-xs">
              <div className="w-20 h-20 border-4 border-secondary border-t-transparent rounded-full animate-spin" />
              <div className="text-center w-full">
                <p className="font-label-caps text-secondary tracking-widest mb-2">GENERATING YOUR LOOK</p>
                <p className="text-on-surface-variant text-sm mb-3">{tryOnJob.statusLabel || "Processing..."}</p>
                <div className="w-full h-1 bg-surface-container rounded-full overflow-hidden">
                  <div className="h-full bg-secondary transition-all duration-500" style={{ width: `${tryOnJob.progress}%` }} />
                </div>
              </div>
            </div>
          ) : store.currentTryOnResult ? (
            <Image src={store.currentTryOnResult} alt="Try-on result" fill className="object-contain drop-shadow-2xl" />
          ) : store.multiViewImages[activeViewIdx] ? (
            <Image src={store.multiViewImages[activeViewIdx].image_url} alt="view" fill className="object-contain" />
          ) : (
            <div className="flex flex-col items-center gap-4 text-on-surface-variant">
              <span className="material-symbols-outlined text-[80px] opacity-30">accessibility_new</span>
              <p className="font-label-caps text-sm">Select items to start try-on</p>
              {store.selectedItems.length > 0 && (
                <button onClick={handleTryOn} className="btn-primary mt-4">
                  Generate Look ({store.selectedItems.length} items)
                </button>
              )}
            </div>
          )}

          {/* Camera controls */}
          <div className="absolute right-8 top-1/2 -translate-y-1/2 flex flex-col gap-4 z-30">
            {[["360","360°"],["zoom_in","ZOOM"],["accessibility","POSE"],["landscape","BG"],["light_mode","LIGHT"]].map(([icon,label])=>(
              <button key={icon} onClick={icon==="360" ? handleTryOn : undefined}
                className="w-14 h-14 glass-panel rounded-2xl flex flex-col items-center justify-center gap-1 hover:border-secondary transition-all group">
                <span className="material-symbols-outlined group-hover:text-secondary">{icon}</span>
                <span className="text-[8px] font-label-caps">{label}</span>
              </button>
            ))}
          </div>
        </div>

        {/* Multi-view strip */}
        <div className="p-8 z-30">
          <div className="max-w-3xl mx-auto flex gap-4 p-4 glass-panel rounded-3xl ai-glow overflow-x-auto">
            {store.multiViewImages.length > 0 ? store.multiViewImages.map((view, i) => (
              <button key={view.pose} onClick={()=>setActiveViewIdx(i)}
                className={`w-20 h-20 rounded-xl overflow-hidden shrink-0 transition-all ${i===activeViewIdx ? "ring-2 ring-secondary ring-offset-2 ring-offset-background" : "grayscale hover:grayscale-0"}`}>
                <Image src={view.image_url} alt={view.pose} width={80} height={80} className="object-cover w-full h-full" />
              </button>
            )) : (
              POSES.map((p, i) => (
                <button key={p} onClick={()=>setActiveViewIdx(i)}
                  className={`w-20 h-20 rounded-xl glass-panel flex flex-col items-center justify-center shrink-0 transition-all ${i===activeViewIdx ? "border-secondary" : "border-outline-variant/10"}`}>
                  <span className="material-symbols-outlined text-on-surface-variant text-sm">image</span>
                  <span className="font-label-caps text-[8px] text-on-surface-variant mt-1 capitalize">{p}</span>
                </button>
              ))
            )}
          </div>
        </div>
      </section>

      {/* Right panel */}
      <aside className="w-[360px] h-full flex flex-col border-l border-outline-variant/20 glass-panel z-50">
        {/* AI Stylist */}
        <div className="p-6 border-b border-outline-variant/20 bg-surface-container/30">
          <div className="flex items-center gap-3 mb-4">
            <div className="w-10 h-10 rounded-full bg-secondary/20 flex items-center justify-center">
              <span className="material-symbols-outlined text-secondary">smart_toy</span>
            </div>
            <div>
              <h3 className="font-body-md font-bold">Stylist AI</h3>
              <p className="font-label-caps text-[10px] text-on-surface-variant">Powered by Couture Engine</p>
            </div>
          </div>
          <div className="flex gap-3 overflow-x-auto pb-2 no-scrollbar">
            {OCCASIONS.map((occ) => (
              <div key={occ.id} className="flex-shrink-0 w-28 aspect-video rounded-xl relative overflow-hidden group cursor-pointer border border-outline-variant/20">
                <div className="absolute inset-0 bg-surface-container-high" />
                <div className="absolute inset-0 flex items-center justify-center p-2 text-center">
                  <div>
                    <p className="font-label-caps text-[9px] text-secondary">{occ.sub}</p>
                    <p className="font-label-caps text-[10px] text-on-surface">{occ.label}</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Outfit cart */}
        <div className="flex-1 overflow-y-auto p-6 space-y-6">
          <div>
            <h4 className="font-label-caps text-xs text-on-surface-variant mb-4 flex justify-between">
              CURRENT LOOK <span>({store.selectedItems.length} ITEMS)</span>
            </h4>
            <div className="space-y-3">
              {store.selectedItems.map((item) => (
                <div key={item.id} className="flex items-center gap-4 p-3 rounded-2xl bg-surface-container-high/50 border border-outline-variant/10">
                  <div className="relative w-12 h-12 rounded-lg overflow-hidden shrink-0">
                    <Image src={item.image_url} alt={item.name} fill className="object-cover" />
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-xs font-semibold truncate">{item.name}</p>
                    <p className="text-[10px] text-on-surface-variant capitalize">{item.category}</p>
                  </div>
                  <div className="flex items-center gap-2">
                    <p className="text-xs font-bold">₹{item.price?.toLocaleString()}</p>
                    <button onClick={()=>store.removeItem(item.id)} className="text-on-surface-variant hover:text-error transition-colors">
                      <span className="material-symbols-outlined text-[16px]">close</span>
                    </button>
                  </div>
                </div>
              ))}
              {store.selectedItems.length === 0 && (
                <p className="text-on-surface-variant text-sm text-center py-6">No items selected</p>
              )}
            </div>
          </div>

          {/* Size rec */}
          <div className="bg-surface-container-high/30 rounded-2xl p-4 border border-secondary/10">
            <div className="flex justify-between items-center mb-4">
              <span className="font-label-caps text-xs text-secondary">AI SIZE MATCH</span>
              <span className="font-label-caps text-[10px] bg-secondary/10 px-2 py-1 rounded text-secondary">95% CONFIDENCE</span>
            </div>
            <div className="flex items-center gap-4">
              <div className="relative w-16 h-16 shrink-0">
                <svg className="w-full h-full -rotate-90">
                  <circle cx="32" cy="32" fill="transparent" r="28" stroke="currentColor" strokeWidth="4" className="text-surface-container-highest" />
                  <circle cx="32" cy="32" fill="transparent" r="28" stroke="currentColor" strokeWidth="4" strokeDasharray="175.9" strokeDashoffset="8.8" className="text-secondary ai-glow" />
                </svg>
                <div className="absolute inset-0 flex items-center justify-center font-bold text-sm">95%</div>
              </div>
              <div>
                <p className="text-xs font-medium">Shirt: L &nbsp;|&nbsp; Jeans: 32</p>
                <p className="text-[10px] text-on-surface-variant">Perfect fit for your measurements</p>
              </div>
            </div>
          </div>

          {/* Buy section */}
          <div className="space-y-4">
            <div className="flex justify-between items-end border-t border-outline-variant/20 pt-4">
              <span className="font-label-caps text-xs">TOTAL ESTIMATE</span>
              <span className="font-headline-md text-2xl text-secondary">₹{totalPrice.toLocaleString()}</span>
            </div>
            <button className="w-full py-4 bg-secondary text-on-secondary rounded-2xl font-bold tracking-widest hover:ai-glow-active transition-all flex items-center justify-center gap-3">
              <span className="material-symbols-outlined">shopping_cart</span>
              BUY ON PARTNER STORES
            </button>
            <div className="flex justify-around opacity-60">
              {["Myntra","AJIO","Amazon","Flipkart"].map((s)=>(
                <span key={s} className="font-label-caps text-[9px] text-on-surface-variant">{s}</span>
              ))}
            </div>
          </div>
        </div>

        {/* Saved outfits strip */}
        <div className="h-28 border-t border-outline-variant/20 p-4">
          <h5 className="font-label-caps text-[10px] text-on-surface-variant mb-2">MY SAVED LOOKS</h5>
          <div className="flex gap-3 overflow-x-auto no-scrollbar">
            {[...Array(3)].map((_,i)=>(
              <div key={i} className="flex-shrink-0 w-16 h-16 rounded-lg bg-surface-container-high border border-outline-variant/30 hover:border-secondary transition-all cursor-pointer" />
            ))}
            <button className="flex-shrink-0 w-16 h-16 rounded-lg bg-surface-container-highest flex items-center justify-center hover:bg-secondary/10 transition-all border border-dashed border-outline-variant">
              <span className="material-symbols-outlined">add</span>
            </button>
          </div>
        </div>
      </aside>
    </div>
  );
}
