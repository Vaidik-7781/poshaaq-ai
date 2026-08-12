"use client";
import { useState } from "react";
import Image from "next/image";
import Link from "next/link";
import Navbar from "@/components/layout/Navbar";
import Footer from "@/components/layout/Footer";
import { likeOutfit } from "@/lib/api";
import toast from "react-hot-toast";

const FEED = [
  { user:"arjun_styles_ai", time:"2h ago", tag:"Luxe Wedding Guest", likes:"1.2k", comments:"42",
    img:"https://lh3.googleusercontent.com/aida-public/AB6AXuD2VK0IM_rRHkooJLzhA1BNzUhp8eRxNK-sc_6qLIgsQg5pgR-z1xFIX1j9VUFpO-_9quKivtVQpohiXa571qeA6Gt7S2QWnL_rNU79oSVaLK8QPJPgA-hFBpYq7vY_1aGQuc4eHjTzNl0CPSuR6Xbvy5TCcmn7-5__ulLDiA1Aag7ku44PBknyIxqWCW2k_mUzo3Sfj8d4fuwsgMf_CepCipEhopFoHrH5pwiLUWRuG1uuf6VPEA9YKo-cUmYBTmC-Nydkd9Dm8-Yj",
    items:["Velvet Emerald Sherwani","Digital Printed Stole","Silver Tapered Trousers","Brogue Hybrid Boots"] },
  { user:"neha_vogue_ai", time:"5h ago", tag:"Cyberpunk Chic", likes:"3.8k", comments:"128",
    img:"https://lh3.googleusercontent.com/aida-public/AB6AXuC_Nn26uqZS-YVyWGgfBr_XAD-_IBUNDnkZBMMkhwBnL4I1tp1xFA-siSt1vV4CvtFCT7FkUMHyaZnUmI83I3kZDPe1qV75trVuKXQKg37M9GDJ_oKOAsIJ-5AO462mijRYxMg2dgBYgb8RJ1uqxHV_Pd6apqT4fE4BymT7fzb6ZIYBkb5YMRzGo42oS-i-yytWkH5ESgE7asjJ2umL8xGIFolsZiMkcE6xdTf2XLawreCKbWBiE1o_pY92kP5kMpuHsYsXTr7FFSxz",
    caption:"Mixing heritage with hardware. The virtual drape of this digital lavender saree is everything.",
    items:["Metallic Tech Puffer","Digital Lavender Saree","Glass-Morphic Heels"] },
];

const LEADERBOARD = [
  { name:"pixel_couture", likes:"12.4k", rank:1, img:"https://lh3.googleusercontent.com/aida-public/AB6AXuBxZJ2q1KdjF6FTqdvHp0i5dbAdMg4wy_T9XMt0wesYUZP-KLCUbyoZPjQakK9h3U7VMDqoiMxkx_awHAGtFEzzZcaXjSzJiT9ieDwNN-cLuwEBntLrPIjAGrUsZGEbIwM7U-Dq1Z7Alp-LEHrOhDP5MHUddjk2hgx8B0eUdFfnWw1oElANNyeE6k9xkJhWlkezkVIlByqTOnfroOdwKwp8QB-Ygy9OLfkSHDD9rRCeTamB8fBZPSeSHxiZ2h1fe1kfsEInMXXl-" },
  { name:"vivaan_vibe",    likes:"9.2k",  rank:2, img:"https://lh3.googleusercontent.com/aida-public/AB6AXuBiUUbNfhJiNKPU_gpuCHug3pI0Cl0S3LmO8WIYpCQZZQwR1IsUSTpFU4-aLIHiDSfsh897zTPCTlcQVTSlUQZWuSc98X68wk6TLL6fKkpRa-D5CnXLsBKVZbbU2oscgBEL4eESQDJo0iHnVj69koTsHMBkElQJN4vexzmbs1zTarAN5S5V0nQZThujIIUNIcWdo0oKeHHfJTVkU8VU3RBrDpu0RG-lQokZmjCTHoX2LZBn4Vx99fVWsNb0t-ZorcHSmrZpeaxCYVmV" },
  { name:"sara_glam_ai",   likes:"8.7k",  rank:3, img:"https://lh3.googleusercontent.com/aida-public/AB6AXuCuQor1Yf-BeNmN8bpz8wGqtckRCyC0QTjP-RBV43fCTy3t7LcZJJe3cdonuE5lsBOZLF_dwxJGLVl0hSXvJ-2VXkVzolbKrtuuFgsfz7xq5gupPCHlm6DsHziSprMrDpqwGiPMGm8ZGoQF7tImzk7Deqp9Sd8JwEKcTivMg7b034mK3G5nzfvKxYkwOuLzsgLVwYaTjy0xmtS7P7uJEQBbSh4mKPo9NujMUygK3pV" },
];

const FILTERS = ["All","College","Wedding","Cocktail","Corporate"];

export default function CommunityPage() {
  const [filter, setFilter] = useState("All");
  const [liked, setLiked] = useState<Record<number,boolean>>({});

  const handleLike = async (index: number, outfitId?: string) => {
    const wasLiked = liked[index];
    setLiked({ ...liked, [index]: !wasLiked }); // optimistic

    if (!outfitId) return; // demo data with no backend id — local-only toggle

    try {
      await likeOutfit(outfitId);
    } catch (err) {
      setLiked((prev) => ({ ...prev, [index]: wasLiked })); // rollback
      toast.error("Couldn't save your like — try again");
    }
  };

  return (
    <div className="bg-background text-on-surface min-h-screen">
      <Navbar />
      <main className="pt-32 pb-24 max-w-[1440px] mx-auto px-5 md:px-16">
        {/* Header */}
        <section className="mb-12">
          <div className="flex flex-col md:flex-row md:items-end justify-between gap-6 mb-8">
            <div>
              <span className="font-label-caps text-label-caps text-secondary mb-2 block uppercase">Digital Couture Feed</span>
              <h1 className="font-display-lg text-[40px] md:text-[64px] leading-none">Global Trends</h1>
            </div>
            <div className="flex flex-wrap gap-3">
              {FILTERS.map((f) => (
                <button key={f} onClick={() => setFilter(f)}
                  className={`px-6 py-2 rounded-full font-label-caps text-label-caps transition-all ${filter===f ? "bg-secondary text-on-secondary animate-pulse-mint" : "glass-panel hover:bg-surface-variant text-on-surface"}`}>
                  {f}
                </button>
              ))}
            </div>
          </div>
        </section>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          {/* Feed */}
          <div className="lg:col-span-8 space-y-12">
            {FEED.map((post, i) => (
              <article key={i} className="glass-panel rounded-2xl overflow-hidden group transition-all duration-500 hover:shadow-2xl">
                <div className="flex items-center p-6 border-b border-outline-variant/20">
                  <div className="w-12 h-12 rounded-full bg-secondary-container flex items-center justify-center font-label-caps text-secondary font-bold">
                    {post.user.slice(0,2).toUpperCase()}
                  </div>
                  <div className="ml-4">
                    <h3 className="font-bold text-on-surface">@{post.user}</h3>
                    <p className="text-xs text-on-surface-variant font-label-caps uppercase tracking-wider">{post.tag} • {post.time}</p>
                  </div>
                  <button className="ml-auto text-on-surface-variant hover:text-error transition-colors">
                    <span className="material-symbols-outlined text-[20px]">flag</span>
                  </button>
                </div>
                <div className="relative aspect-[4/5] overflow-hidden">
                  <Image src={post.img} alt={post.user} fill className="object-cover transition-transform duration-700 group-hover:scale-105" />
                  <div className="absolute inset-0 bg-gradient-to-t from-background/80 via-transparent to-transparent opacity-0 group-hover:opacity-100 transition-opacity flex items-end p-8">
                    <div className="flex gap-4">
                      {["share","favorite"].map((icon) => (
                        <button key={icon} className="p-4 rounded-full bg-surface-container/90 backdrop-blur text-on-surface hover:bg-secondary hover:text-on-secondary transition-all">
                          <span className="material-symbols-outlined">{icon}</span>
                        </button>
                      ))}
                    </div>
                  </div>
                </div>
                <div className="p-6 space-y-4">
                  <div className="flex items-center gap-6">
                    <button onClick={() => handleLike(i, (post as any).id)} className="flex items-center gap-1">
                      <span className={`material-symbols-outlined ${liked[i] ? "text-secondary" : "text-on-surface-variant"}`} style={{fontVariationSettings: liked[i] ? "'FILL' 1" : "'FILL' 0"}}>favorite</span>
                      <span className="text-sm font-label-caps">{post.likes}</span>
                    </button>
                    <div className="flex items-center gap-1">
                      <span className="material-symbols-outlined text-on-surface-variant">chat_bubble</span>
                      <span className="text-sm font-label-caps">{post.comments}</span>
                    </div>
                    <div className="ml-auto flex items-center gap-3">
                      <button className="w-8 h-8 rounded-full bg-[#25D366]/20 flex items-center justify-center text-[#25D366] hover:bg-[#25D366] hover:text-white transition-all">
                        <span className="material-symbols-outlined text-sm">share</span>
                      </button>
                      <button className="w-8 h-8 rounded-full bg-[#E1306C]/20 flex items-center justify-center text-[#E1306C] hover:bg-[#E1306C] hover:text-white transition-all">
                        <span className="material-symbols-outlined text-sm">photo_camera</span>
                      </button>
                    </div>
                  </div>
                  {post.caption && <p className="text-on-surface-variant">"{post.caption}"</p>}
                  <div>
                    <h4 className="font-label-caps text-label-caps text-on-surface-variant uppercase mb-2">Style Inventory</h4>
                    <ul className="flex flex-wrap gap-2">
                      {post.items.map((item) => (
                        <li key={item} className="px-3 py-1 bg-surface-container rounded-lg text-xs border border-outline/10 text-on-surface">{item}</li>
                      ))}
                    </ul>
                  </div>
                  <Link href="/tryon">
                    <button className="w-full py-3 border border-secondary/30 text-secondary rounded-xl font-label-caps text-xs hover:bg-secondary hover:text-on-secondary transition-all mt-2">
                      TRY THIS OUTFIT
                    </button>
                  </Link>
                </div>
              </article>
            ))}
          </div>

          {/* Sidebar */}
          <aside className="lg:col-span-4 space-y-6">
            {/* Generate */}
            <div className="glass-panel rounded-2xl p-6 border border-secondary/20">
              <div className="flex items-center gap-3 mb-4">
                <span className="material-symbols-outlined text-secondary">auto_awesome</span>
                <span className="font-label-caps text-label-caps text-secondary">AI STYLIST ENGINE</span>
              </div>
              <h2 className="font-headline-md text-on-surface mb-2">Create Your Look</h2>
              <p className="text-body-md text-on-surface-variant mb-6">Let our Virtual Stylist generate a trending ensemble just for you.</p>
              <Link href="/tryon">
                <button className="w-full py-4 rounded-xl bg-secondary text-on-secondary font-bold flex items-center justify-center gap-2 hover:scale-[1.02] active:scale-95 transition-all animate-pulse-mint">
                  <span className="material-symbols-outlined">accessibility_new</span>Generate Look
                </button>
              </Link>
            </div>

            {/* Leaderboard */}
            <div className="glass-panel rounded-2xl p-6 border border-outline-variant/10">
              <div className="flex items-center justify-between mb-8">
                <h2 className="font-headline-md text-on-surface">Leaderboard</h2>
                <span className="material-symbols-outlined text-tertiary">trending_up</span>
              </div>
              <div className="space-y-6">
                {LEADERBOARD.map((user) => (
                  <div key={user.name} className="flex items-center gap-4 group cursor-pointer">
                    <div className="relative">
                      <div className={`w-14 h-14 rounded-full overflow-hidden border-2 p-0.5 ${user.rank===1 ? "border-secondary" : "border-outline/20"}`}>
                        <Image src={user.img} alt={user.name} width={56} height={56} className="rounded-full object-cover w-full h-full" />
                      </div>
                      <div className={`absolute -bottom-1 -right-1 w-6 h-6 rounded-full flex items-center justify-center text-[10px] font-bold ${user.rank===1 ? "bg-secondary text-on-secondary" : "bg-surface-variant text-on-surface"}`}>
                        {user.rank}
                      </div>
                    </div>
                    <div className="flex-1">
                      <h4 className="font-bold text-on-surface group-hover:text-secondary transition-colors">@{user.name}</h4>
                      <p className="text-xs text-on-surface-variant font-label-caps">{user.likes} LIKES THIS WEEK</p>
                    </div>
                    <span className="material-symbols-outlined text-tertiary text-sm">trending_up</span>
                  </div>
                ))}
              </div>
              <button className="w-full mt-8 text-on-surface-variant hover:text-primary text-xs font-label-caps flex items-center justify-center gap-2">
                VIEW ALL RANKINGS <span className="material-symbols-outlined text-sm">arrow_forward</span>
              </button>
            </div>
          </aside>
        </div>
      </main>

      <div className="md:hidden fixed bottom-6 left-1/2 -translate-x-1/2 z-[60]">
        <Link href="/tryon">
          <button className="px-8 py-4 rounded-full bg-gradient-to-r from-background to-secondary text-on-secondary font-bold flex items-center gap-2 shadow-2xl animate-pulse-mint">
            <span className="material-symbols-outlined">auto_awesome</span>Virtual Try-On
          </button>
        </Link>
      </div>
      <Footer />
    </div>
  );
}
