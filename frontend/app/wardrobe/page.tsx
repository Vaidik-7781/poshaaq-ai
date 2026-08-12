"use client";
import { useCallback, useState } from "react";
import Image from "next/image";
import { useDropzone } from "react-dropzone";
import Navbar from "@/components/layout/Navbar";
import Footer from "@/components/layout/Footer";
import EmptyState from "@/components/common/EmptyState";
import ErrorState from "@/components/common/ErrorState";
import { useWardrobe } from "@/hooks/useWardrobe";

const CATEGORIES = ["All","Tops","Bottoms","Outerwear","Ethnic Wear","Footwear"];

export default function WardrobePage() {
  const [activeFilter, setActiveFilter] = useState("All");
  const [category, setCategory] = useState("Outerwear");
  const [removeBg, setRemoveBg] = useState(true);

  const apiCategory = activeFilter === "All" ? undefined : activeFilter.toLowerCase().replace(" ", "_");
  const { items, loading, uploading, error, uploadItem, removeItem, refetch } = useWardrobe(apiCategory);

  const onDrop = useCallback(
    (accepted: File[]) => {
      if (!accepted.length) return;
      uploadItem(accepted[0], { category: category.toLowerCase(), removeBg });
    },
    [category, removeBg, uploadItem],
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop, accept: { "image/*": [] }, maxFiles: 1,
  });

  const filtered = items; // category filtering now happens server-side via useWardrobe(apiCategory)

  return (
    <div className="bg-background text-on-surface min-h-screen flex flex-col">
      <Navbar />
      <main className="flex-grow pt-24 md:pr-80 px-5 md:px-16 py-8 max-w-[1440px] mx-auto w-full">
        <div className="mb-12">
          <h1 className="font-display-lg text-[40px] md:text-[64px] text-on-surface mb-2">Digital Wardrobe</h1>
          <p className="font-body-lg text-on-surface-variant max-w-2xl">
            Manage your physical collection in a digital space. Our AI extracts each item so you can virtually try them on with our seasonal catalog.
          </p>
        </div>

        {/* Upload zone */}
        <section className="mb-16">
          <div className={`glass-panel rounded-3xl p-8 md:p-12 border-2 border-dashed transition-all ${isDragActive ? "border-secondary bg-secondary/5" : "border-outline-variant/50 hover:border-secondary/50"}`}>
            <div className="flex flex-col md:flex-row items-center gap-10">
              <div className="flex-grow text-center md:text-left">
                <div className="inline-flex items-center justify-center w-16 h-16 rounded-full bg-secondary-container/30 text-secondary mb-6">
                  <span className="material-symbols-outlined text-4xl">cloud_upload</span>
                </div>
                <h2 className="font-headline-md text-headline-md text-on-surface mb-4">Add New Piece</h2>
                <p className="font-body-md text-on-surface-variant mb-8">Drag high-resolution photos here. For best results, use a neutral background.</p>
                <div className="flex flex-wrap items-center gap-6 justify-center md:justify-start">
                  <div className="flex flex-col gap-2">
                    <label className="font-label-caps text-label-caps text-secondary">Category</label>
                    <select value={category} onChange={(e)=>setCategory(e.target.value)}
                      className="bg-surface-container-high border border-outline-variant rounded-xl px-4 py-2 font-body-md text-on-surface outline-none focus:border-secondary">
                      {["Outerwear","Tops","Bottoms","Ethnic Wear","Footwear"].map((c)=><option key={c}>{c}</option>)}
                    </select>
                  </div>
                  <div className="flex items-center gap-3 bg-surface-container-high px-4 py-3 rounded-xl border border-outline-variant">
                    <span className="font-body-md text-on-surface text-sm">Auto-Remove Background</span>
                    <button onClick={()=>setRemoveBg(!removeBg)}
                      className={`w-10 h-6 rounded-full relative transition-colors ${removeBg ? "bg-secondary" : "bg-outline"}`}>
                      <div className={`absolute top-1 w-4 h-4 bg-white rounded-full transition-transform ${removeBg ? "translate-x-5" : "translate-x-1"}`} />
                    </button>
                  </div>
                </div>
              </div>
              <div {...getRootProps()}
                className="w-full md:w-64 h-64 border-2 border-outline-variant rounded-2xl flex flex-col items-center justify-center bg-surface-container-lowest/50 cursor-pointer hover:bg-secondary/5 transition-colors">
                <input {...getInputProps()} />
                <span className="material-symbols-outlined text-on-surface-variant text-5xl mb-2">add_a_photo</span>
                <span className="font-label-caps text-label-caps text-on-surface-variant">Click to browse</span>
              </div>
            </div>
          </div>
        </section>

        {/* Grid */}
        <section>
          <div className="flex items-center justify-between mb-8">
            <h3 className="font-headline-md text-headline-md text-on-surface">
              Your Collection <span className="text-on-surface-variant font-body-md ml-2">({items.length} Items)</span>
            </h3>
            <div className="flex gap-2 overflow-x-auto">
              {CATEGORIES.map((c)=>(
                <button key={c} onClick={()=>setActiveFilter(c)}
                  className={`px-4 py-2 rounded-full border font-label-caps text-label-caps whitespace-nowrap transition-all ${activeFilter===c ? "border-secondary bg-secondary/10 text-secondary" : "border-outline-variant text-on-surface hover:border-secondary/50"}`}>
                  {c}
                </button>
              ))}
            </div>
          </div>

          {loading ? (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
              {[...Array(4)].map((_, i) => (
                <div key={i} className="aspect-[3/4] rounded-2xl bg-surface-container-high animate-pulse" />
              ))}
            </div>
          ) : error ? (
            <ErrorState message={error} onRetry={refetch} />
          ) : filtered.length === 0 ? (
            <EmptyState
              icon="checkroom"
              title="Your wardrobe is empty"
              message="Upload photos of your existing clothes to mix and match with our virtual catalog and discover new outfits."
            />
          ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
            {filtered.map((item)=>(
              <div key={item.id} className="group relative flex flex-col glass-panel rounded-2xl overflow-hidden hover:shadow-2xl transition-all duration-500">
                <div className="aspect-[3/4] bg-surface-container-lowest flex items-center justify-center p-8 relative overflow-hidden">
                  <div className="absolute inset-0 bg-gradient-to-tr from-secondary/5 to-transparent opacity-0 group-hover:opacity-100 transition-opacity" />
                  <Image src={item.clean_image_url || item.image_url} alt={item.brand || item.category || "Wardrobe item"} fill className="object-contain group-hover:scale-105 transition-transform duration-700" />
                  <button onClick={()=>removeItem(item.id)}
                    className="absolute top-4 right-4 w-10 h-10 rounded-full bg-error-container/80 text-on-error-container backdrop-blur-md opacity-0 group-hover:opacity-100 transition-all flex items-center justify-center">
                    <span className="material-symbols-outlined text-lg">delete</span>
                  </button>
                </div>
                <div className="p-5 flex flex-col gap-3">
                  <div className="flex justify-between items-start">
                    <div>
                      <span className="font-label-caps text-[10px] text-secondary tracking-widest uppercase">{item.category}</span>
                      <h4 className="font-body-lg font-semibold text-on-surface">{item.brand || "Wardrobe Item"}</h4>
                    </div>
                    {item.color && <div className="w-4 h-4 rounded-full border border-outline-variant" style={{ background: item.color }} />}
                  </div>
                  <button className="w-full py-3 rounded-xl bg-secondary-container text-on-secondary-container font-label-caps text-label-caps hover:bg-secondary hover:text-on-secondary transition-all flex items-center justify-center gap-2">
                    <span className="material-symbols-outlined text-sm">auto_fix_high</span>MIX WITH CATALOG
                  </button>
                </div>
              </div>
            ))}
            <div className="border-2 border-dashed border-outline-variant/30 rounded-xl flex flex-col items-center justify-center gap-4 group cursor-pointer hover:border-secondary transition-all min-h-[350px]">
              <div className="w-16 h-16 rounded-full bg-surface-container-high flex items-center justify-center group-hover:bg-secondary/20 transition-all">
                <span className="material-symbols-outlined text-secondary text-[32px]">add_circle</span>
              </div>
              <span className="font-label-caps text-label-caps text-on-surface-variant group-hover:text-secondary">Add More Items</span>
            </div>
          </div>
          )}
        </section>
      </main>

      {/* Right AI panel */}
      <aside className="fixed right-0 top-20 h-[calc(100vh-80px)] w-80 bg-surface-container/80 backdrop-blur-2xl border-l border-white/10 shadow-2xl hidden xl:flex flex-col p-6 gap-4">
        <div className="font-label-caps text-label-caps text-secondary mb-1">AI STYLIST</div>
        <div className="font-body-md text-on-surface-variant">Virtual Try-On Engine</div>
        <nav className="flex flex-col gap-2 mt-4">
          {[["accessibility_new","Body Scan",true],["texture","Fabric Texture",false],["light_mode","Lighting",false],["accessibility","Pose",false],["layers","Layering",false]].map(([icon,label,active])=>(
            <button key={label as string} className={`flex items-center gap-4 p-4 rounded-xl transition-all ${active ? "bg-secondary text-on-secondary" : "text-on-surface hover:bg-white/5"}`}>
              <span className="material-symbols-outlined">{icon}</span>
              <span className="font-body-md">{label}</span>
            </button>
          ))}
        </nav>
        <div className="mt-auto pt-6 border-t border-outline-variant/30">
          <button className="w-full py-4 bg-tertiary text-on-tertiary rounded-xl font-label-caps text-label-caps flex items-center justify-center gap-2 hover:brightness-110 transition-all">
            <span className="material-symbols-outlined">electric_bolt</span>GENERATE LOOK
          </button>
        </div>
      </aside>

      <div className="fixed bottom-8 left-1/2 -translate-x-1/2 z-50">
        <button className="px-8 py-4 bg-gradient-to-r from-primary-container to-secondary-container border border-secondary/30 rounded-full flex items-center gap-3 mint-glow hover:scale-105 transition-all shadow-2xl">
          <span className="material-symbols-outlined text-secondary">stylus</span>
          <span className="font-label-caps text-label-caps text-on-surface tracking-widest">START VIRTUAL TRY-ON</span>
        </button>
      </div>
      <Footer />
    </div>
  );
}
