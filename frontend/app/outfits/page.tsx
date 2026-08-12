"use client";
import { useState } from "react";
import { useUser } from "@clerk/nextjs";
import Image from "next/image";
import Link from "next/link";
import Navbar from "@/components/layout/Navbar";
import Footer from "@/components/layout/Footer";
import { deleteOutfit } from "@/lib/api";
import toast from "react-hot-toast";

const MY_OUTFITS = [
  { id:"1", name:"Ethereal Silk Set",  tag:"WEDDING LUXE", price:"₹42,500", date:"Oct 12, 2024", img:"https://lh3.googleusercontent.com/aida-public/AB6AXuCU-yZVt4IHJ1sfw49Ua1LgW4YajH3_wFJEgZuMIFop5cAiDgkHKBb6L8GcdRwEHpUXDS4mDYs36sp29nk48MigxGZDOYrRLvDmm8XicVDX1s33IqVXyhKOCj6f8Sk_2ojtqqnLVZPLwpmQBdHFYWce8Lltfqa6EYyYdrkm6V3tSv53cX81uD-_p7PKW-HpqsWjlzezq74qqRVPIA2tzjwVqj5Wti8z7h4kPHWvu7PbVZnMPeViViG3qHRHiKMhulPWSeBfIhGUnn3" },
  { id:"2", name:"Cyber Velvet Suit",  tag:"COCKTAIL",     price:"₹28,900", date:"Oct 08, 2024", img:"https://lh3.googleusercontent.com/aida-public/AB6AXuA4C8WmorQQMDqUoWl0bWJX7rTNf_JSoxjJIbucXbDrpmSH5nZoH_xAtrd7xF89gl92QvTOegOZ-LsS4XSzK0i5lfGqdKewbwEqDYV1VCRQJgUkbQExd79LIASsqOtEiA8clN9phAnTvIl74H0esuBwXq7xBy22KwHiz_GTaowpuh0NiZwoYVf5n13PR6ILbluPiYihCB7OPqbV-jU6qdlTd67rBnXRmtAdEQluGHnSXzA-hDSw1UPE965PnpznE-yi1gJRwgpoAVui" },
  { id:"3", name:"Draped Serenity",    tag:"OFFICE LUXE",  price:"₹15,200", date:"Sep 29, 2024", img:"https://lh3.googleusercontent.com/aida-public/AB6AXuDWmfT8Vkn7ZxhzxwMVil5PaTLJU0cKLC3R70a703xSwoNfU2hSbBPQJOmmZobSrYlJA70GKHyNyJm_VDmMZNuAWmQ08yxoc1Gk5tjg9fAcGVl8qB2Uyym6p47Q3LQ2uaVW-Yj9otEUQytOFiQH0GyOMAaRwWUCK7tlmdNSktGyX1fIN6_La5R4TNUJCdXczbwxX4kOq6WpzV7inOJE8GojCIRrov0zoOJYmTTVCShTXqOHPhzHu8DdG1Xf6i1s1HLxKzfMEmJKINxQ" },
];

const COMMUNITY_OUTFITS = [
  { user:"arjun_styles_ai", tag:"WEDDING", likes:"1.2k", img:"https://lh3.googleusercontent.com/aida-public/AB6AXuBQ05OHA9kLScpNc-qrrQpQxHCuJJsLaejIdzpsjyVmmcHMzK_HENIzfwzo-m3cAwM9J1-8R_3RjHrOPXqPZ0ZQnJ2dil7UiK0er05zW15XJ7Zk4nwYDxfSCVcEO5v2EWnvyZ3ElTKs5wrDuK82BLJ7KHyn1JJmpal2UhxIZRhJXjb30weje0vTjdpy3P5yyEywoxmVB0ZyZXsAG8NwrO18wfUGdZkxMISuPnaeyvxLDu9Y8GAzZLlJHUELwuF3b_kDRBLURuONkCZd", items:["Midnight Saree","Lavender Corset","Silver Choker"] },
  { user:"neha_vogue_ai",   tag:"FUSION",  likes:"3.8k", img:"https://lh3.googleusercontent.com/aida-public/AB6AXuBDT3iLClSeHgxpoDVi_sqUab2KdK5UcoArA2j3IThVtPNcmLJfLqNGLCKwG6p1unaPUiswKswsCXkcDR9UckXEsYDLKUGFtFaFLFiQM4VLsWfwGeV6zNXIRzhQnWwffZUmIX3HgldhIMCdXbdUWEtvbHo1qZ4cMmC-mcSIVQjkg_TbgD8oW9AyLZR1LDHU4438MTvZKJ0vM2S9iGfE5DI-gTglZA-XCvmcJkIaxoClAbxngKpbPgR6FwC749MwJ5aESaOa4Fzi30LJ", items:["Metallic Lehenga","Fiber-Optic Dupatta"] },
  { user:"v_mehta",          tag:"STREET", likes:"2.4k", img:"https://lh3.googleusercontent.com/aida-public/AB6AXuAPibfXcv6TdHLFsocLa4TG6x7nNVGhGRxJ596YYN2StQe_UP0XUve937K7hLxz8SP9kwjerLvhMO95WMazXxym9LPqjM4eG-vgVt4ZlcYfi8MqNW-d-_snudxf-tdjaq5PpPV72K8AZKh8SohgIezvUEUwsW2wB4NXYInxQtdCu1AzGkVn7PT_oERumREgqpp93XMDKhQR8ZqwiTcK_XvK_vFf1qSwCS15PxTHXF6uWtXvHkZIx0GazfSVHvgBhu_zAlEVP50ROz4I", items:["Oversized Blazer","Sheer Top"] },
];

const FILTERS = ["ALL LOOKS","WEDDING","COCKTAIL","OFFICE LUXE","STREETWEAR"];

export default function OutfitsPage() {
  const [tab, setTab] = useState<"my"|"community">("my");
  const [filter, setFilter] = useState("ALL LOOKS");
  const { user } = useUser();
  const [myOutfits, setMyOutfits] = useState(MY_OUTFITS);

  const handleDelete = async (outfitId: string) => {
    const previous = myOutfits;
    setMyOutfits(myOutfits.filter((o) => o.id !== outfitId)); // optimistic
    if (!user) return; // demo data, no backend id to delete
    try {
      await deleteOutfit(outfitId, user.id);
      toast.success("Outfit deleted");
    } catch {
      setMyOutfits(previous); // rollback
      toast.error("Couldn't delete outfit — try again");
    }
  };

  return (
    <div className="bg-background text-on-surface min-h-screen flex flex-col">
      <Navbar />
      <main className="flex-grow pt-32 pb-20 px-5 md:px-16 max-w-[1440px] mx-auto">
        <div className="mb-12">
          <h1 className="font-display-lg text-[40px] md:text-[64px] text-on-surface mb-4">Saved Outfits</h1>
          <p className="font-body-lg text-on-surface-variant max-w-2xl">Refine your digital wardrobe or discover trending combinations curated by the POSHAAQ community.</p>
        </div>

        {/* Tabs + Filters */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 mb-10 border-b border-outline-variant/20 pb-4">
          <div className="flex gap-8">
            {(["my","community"] as const).map((t) => (
              <button key={t} onClick={() => setTab(t)}
                className={`relative pb-4 font-label-caps text-label-caps tracking-widest transition-all ${tab===t ? "text-secondary" : "text-on-surface-variant hover:text-primary"}`}>
                {t === "my" ? "MY OUTFITS" : "COMMUNITY"}
                <div className={`absolute bottom-0 left-0 w-full h-[2px] bg-secondary transition-opacity ${tab===t ? "opacity-100" : "opacity-0"}`} />
              </button>
            ))}
          </div>
          <div className="flex gap-2 overflow-x-auto pb-2 md:pb-0">
            {FILTERS.map((f) => (
              <button key={f} onClick={() => setFilter(f)}
                className={`px-4 py-2 rounded-full font-label-caps text-[10px] whitespace-nowrap transition-colors ${filter===f ? "border border-secondary text-secondary bg-secondary/10" : "border border-outline-variant/30 text-on-surface-variant hover:border-primary/50"}`}>
                {f}
              </button>
            ))}
          </div>
        </div>

        {/* My Outfits */}
        {tab === "my" && (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
            {myOutfits.map((outfit) => (
              <div key={outfit.id} className="glass-panel rounded-xl overflow-hidden flex flex-col group hover:shadow-[0_0_30px_rgba(182,166,255,0.15)] transition-all duration-500">
                <div className="relative aspect-[3/4] overflow-hidden">
                  <Image src={outfit.img} alt={outfit.name} fill className="object-cover group-hover:scale-110 transition-transform duration-700" />
                  <div className="absolute top-4 right-4">
                    <button className="w-8 h-8 rounded-full bg-background/40 backdrop-blur-md flex items-center justify-center text-on-surface hover:bg-secondary hover:text-on-secondary transition-colors">
                      <span className="material-symbols-outlined text-[18px]">share</span>
                    </button>
                  </div>
                  <div className="absolute bottom-0 left-0 w-full p-4 bg-gradient-to-t from-background/80 to-transparent">
                    <span className="font-label-caps text-[10px] text-secondary bg-secondary/10 px-2 py-1 rounded">{outfit.tag}</span>
                  </div>
                </div>
                <div className="p-6 flex flex-col gap-4">
                  <div className="flex justify-between items-start">
                    <div>
                      <h3 className="font-headline-md text-[18px] text-primary mb-1">{outfit.name}</h3>
                      <p className="font-body-md text-[13px] text-on-surface-variant">Saved {outfit.date}</p>
                    </div>
                    <p className="font-label-caps text-secondary text-sm">{outfit.price}</p>
                  </div>
                  <div className="grid grid-cols-2 gap-2">
                    <Link href="/tryon">
                      <button className="w-full flex items-center justify-center gap-2 py-3 bg-secondary text-on-secondary rounded-lg font-label-caps text-[10px] active:scale-95 transition-all">
                        <span className="material-symbols-outlined text-[16px]">accessibility_new</span>TRY AGAIN
                      </button>
                    </Link>
                    <button onClick={() => handleDelete(outfit.id)}
                      className="flex items-center justify-center gap-2 py-3 border border-outline-variant/30 text-on-surface-variant rounded-lg font-label-caps text-[10px] hover:border-error hover:text-error transition-all">
                      <span className="material-symbols-outlined text-[16px]">delete</span>DELETE
                    </button>
                  </div>
                </div>
              </div>
            ))}
            <div className="border-2 border-dashed border-outline-variant/30 rounded-xl flex flex-col items-center justify-center gap-4 group cursor-pointer hover:border-secondary transition-all min-h-[400px]">
              <div className="w-16 h-16 rounded-full bg-surface-container-high flex items-center justify-center group-hover:bg-secondary/20 transition-all">
                <span className="material-symbols-outlined text-secondary text-[32px]">add</span>
              </div>
              <span className="font-label-caps text-label-caps text-on-surface-variant group-hover:text-secondary">CREATE NEW LOOK</span>
            </div>
          </div>
        )}

        {/* Community */}
        {tab === "community" && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {COMMUNITY_OUTFITS.map((outfit, i) => (
              <div key={i} className="glass-panel rounded-2xl overflow-hidden group">
                <div className="flex items-center p-4 border-b border-outline-variant/10">
                  <div className="w-10 h-10 rounded-full bg-secondary-container flex items-center justify-center font-label-caps text-[10px] text-secondary">
                    {outfit.user.slice(0,2).toUpperCase()}
                  </div>
                  <div className="ml-3">
                    <h4 className="font-bold text-on-surface text-sm">@{outfit.user}</h4>
                    <p className="text-[10px] text-on-surface-variant font-label-caps uppercase">{outfit.tag}</p>
                  </div>
                  <div className="ml-auto flex items-center gap-1 text-on-surface-variant">
                    <span className="material-symbols-outlined text-secondary text-[16px]" style={{fontVariationSettings:"'FILL' 1"}}>favorite</span>
                    <span className="text-sm font-label-caps">{outfit.likes}</span>
                  </div>
                </div>
                <div className="relative aspect-[4/5] overflow-hidden">
                  <Image src={outfit.img} alt={outfit.user} fill className="object-cover group-hover:scale-105 transition-transform duration-700" />
                </div>
                <div className="p-6">
                  <p className="font-label-caps text-[10px] text-on-surface-variant mb-3">CONTAINS:</p>
                  <ul className="flex flex-wrap gap-2 mb-6">
                    {outfit.items.map((item) => (
                      <li key={item} className="bg-surface-container-high px-3 py-1 rounded text-[11px] text-primary">{item}</li>
                    ))}
                  </ul>
                  <Link href="/tryon">
                    <button className="w-full py-4 bg-primary-container border border-secondary text-secondary rounded-xl font-label-caps text-label-caps hover:bg-secondary hover:text-on-secondary transition-all active:scale-95">
                      TRY THIS OUTFIT
                    </button>
                  </Link>
                </div>
              </div>
            ))}
          </div>
        )}
      </main>

      <div className="fixed bottom-10 left-1/2 -translate-x-1/2 z-40">
        <Link href="/tryon">
          <button className="px-8 py-4 bg-gradient-to-r from-surface-container-lowest to-secondary-container text-secondary rounded-full font-label-caps text-label-caps tracking-widest shadow-2xl border border-secondary/20 flex items-center gap-3 hover:scale-105 active:scale-95 transition-all">
            <span className="material-symbols-outlined animate-pulse" style={{fontVariationSettings:"'FILL' 1"}}>magic_button</span>
            START VIRTUAL TRY-ON
          </button>
        </Link>
      </div>
      <Footer />
    </div>
  );
}
