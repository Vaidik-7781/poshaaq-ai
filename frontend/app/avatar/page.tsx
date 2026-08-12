"use client";
import { useState } from "react";
import Image from "next/image";
import Navbar from "@/components/layout/Navbar";
import Footer from "@/components/layout/Footer";
import AvatarCanvas from "@/components/avatar/AvatarCanvas";
import { usePoshaaqStore } from "@/store/poshaaqStore";

const LOGO = "https://drive.google.com/uc?export=view&id=1Dm-a9-q71JXS2yxoDOAkVDXydEMsNJeH";
const AVATAR_IMG = "https://lh3.googleusercontent.com/aida-public/AB6AXuDNYN6jW3iuu-PrxjVwHcKOHZn9d8tiYBem79AVZkjbUOiCFhDbd1C4s7c750uM3vX6BWK14u3xEyNG0gKfp4VckrMpV6POtrguP3v4CiYGwN_aLxTobnwRoCoRXSf_kY45BXiVgxB78G_cxZlQoHVuewbAK1QHHi4LNkJToU4MFp6yyxkQXoi4SJq1EzOUG7Qj88sne41xaKqkBXMk_f2M74kUdSJc-3kHGWnCO72S3Baoh2Ah5B8mHnRd8o7hln5bfxIOvPiSDuQg";

const BRANDS = [
  { name:"MYNTRA",    shirt:"L (42)",   trousers:"34 Regular", ethnic:"42 Long",    conf:95 },
  { name:"AJIO LUXE", shirt:"IT 50",    trousers:"EU 48",      ethnic:"L",          conf:92 },
  { name:"TATA CLiQ", shirt:"42",       trousers:"34",         ethnic:"XL (Tailored)",conf:88 },
  { name:"ZARA",      shirt:"XL (Slim)",trousers:"42",         ethnic:"N/A",        conf:96 },
];
const SKIN_TONES = ["#F3D1B4","#D9A67E","#B67851","#8D5524","#5C3818"];

export default function AvatarPage() {
  const { avatarMeshUrl, avatarPreviewUrl, skinTone } = usePoshaaqStore();
  const [height, setHeight] = useState(182);
  const [chest, setChest] = useState(102);
  const [waist, setWaist] = useState(84);
  const [hip, setHip] = useState(96);
  const [skinTone, setSkinTone] = useState("#D9A67E");

  return (
    <div className="bg-background text-on-surface min-h-screen">
      <Navbar />
      <main className="pt-24 pb-16 px-5 md:px-16 max-w-[1440px] mx-auto">
        {/* Background grid */}
        <div className="fixed inset-0 pointer-events-none opacity-10 bg-grid-dots" />

        <div className="relative z-10 grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
          {/* Left: measurements */}
          <aside className="lg:col-span-3 space-y-6">
            <div className="glass-panel rounded-xl p-6 relative overflow-hidden">
              <div className="shimmer-bg absolute inset-0 pointer-events-none" />
              <h3 className="font-label-caps text-label-caps text-secondary mb-4 flex items-center gap-2">
                <span className="material-symbols-outlined text-[16px]">analytics</span>MORPHOLOGICAL ANALYSIS
              </h3>
              <div className="flex justify-between items-end border-b border-outline-variant/30 pb-2 mb-3">
                <span className="text-on-surface-variant font-label-caps text-[10px]">BODY SHAPE</span>
                <span className="font-headline-md text-primary leading-none text-xl">ATHLETIC</span>
              </div>
              <p className="text-on-surface-variant font-body-md text-sm">High shoulder-to-waist ratio detected. AI suggests structured tailoring for blazers and tapered fits for ethnic wear.</p>
            </div>

            <div className="glass-panel rounded-xl p-6">
              <h3 className="font-label-caps text-label-caps text-secondary mb-4">SURGICAL METRICS (CM)</h3>
              <div className="space-y-3">
                {[["Shoulder","44.5"],["Sleeve Length","62.0"],["Inseam","81.5"],["Neck","39.0"]].map(([k,v])=>(
                  <div key={k} className="flex justify-between group">
                    <span className="text-on-surface-variant group-hover:text-primary transition-colors">{k}</span>
                    <span className="font-label-caps text-primary">{v}</span>
                  </div>
                ))}
              </div>
            </div>

            <div className="glass-panel rounded-xl p-6">
              <h3 className="font-label-caps text-label-caps text-secondary mb-4">DERMAL TONE</h3>
              <div className="flex gap-2 justify-between">
                {SKIN_TONES.map((tone) => (
                  <button key={tone} onClick={()=>setSkinTone(tone)}
                    className={`w-8 h-8 rounded-full transition-transform active:scale-90 ${skinTone===tone ? "ring-2 ring-secondary ring-offset-2 ring-offset-background scale-110" : "border-2 border-white/20"}`}
                    style={{ background: tone }} />
                ))}
              </div>
            </div>
          </aside>

          {/* Center: 3D avatar */}
          <section className="lg:col-span-6 relative lg:h-[700px] glass-panel rounded-2xl overflow-hidden group">
            <div className="absolute inset-0 flex items-center justify-center">
              <AvatarCanvas
                meshUrl={avatarMeshUrl}
                skinTone={skinTone}
                fallbackImageUrl={avatarPreviewUrl || AVATAR_IMG}
                className="w-full h-full"
              />
            </div>
            <div className="absolute top-6 left-6 flex flex-col gap-2">
              <button className="p-2 glass-panel rounded-lg hover:bg-secondary/20 transition-all">
                <span className="material-symbols-outlined text-primary">view_in_ar</span>
              </button>
              <button className="p-2 glass-panel rounded-lg hover:bg-secondary/20 transition-all">
                <span className="material-symbols-outlined text-primary">videocam</span>
              </button>
            </div>
            <div className="absolute bottom-6 left-1/2 -translate-x-1/2">
              <button className="px-6 py-3 glass-panel rounded-full font-label-caps text-label-caps text-primary hover:text-secondary flex items-center gap-2 transition-all">
                <span className="material-symbols-outlined text-sm">refresh</span>ROTATE VIEW
              </button>
            </div>
            <div className="absolute top-6 right-6 text-right font-label-caps text-[10px] text-secondary/60">
              <div className="flex items-center justify-end gap-2">STATUS: SYNCED <div className="w-1.5 h-1.5 rounded-full bg-tertiary animate-pulse" /></div>
              <div>LATENCY: 14MS</div>
              <div>VERTICES: 1.2M</div>
            </div>
          </section>

          {/* Right: adjustments */}
          <aside className="lg:col-span-3 space-y-6">
            <button className="w-full p-6 glass-panel rounded-xl border-dashed border-secondary/30 hover:border-secondary transition-all group flex flex-col items-center gap-3">
              <span className="material-symbols-outlined text-3xl text-secondary group-hover:scale-110 transition-transform">cloud_upload</span>
              <span className="font-label-caps text-label-caps text-on-surface-variant group-hover:text-primary">RE-UPLOAD SCAN PHOTO</span>
            </button>

            <div className="glass-panel rounded-xl p-6 space-y-6">
              <h3 className="font-label-caps text-label-caps text-secondary">MANUAL MORPHING</h3>
              {[["Height",height,setHeight,150,210,"cm"],["Chest",chest,setChest,60,140,"cm"],["Waist",waist,setWaist,55,120,"cm"],["Hip",hip,setHip,60,130,"cm"]].map(([label,val,set,min,max,unit])=>(
                <div key={label as string} className="space-y-2">
                  <div className="flex justify-between font-label-caps text-[10px]">
                    <span className="text-on-surface-variant uppercase">{label}</span>
                    <span className="text-primary">{val} {unit}</span>
                  </div>
                  <input type="range" min={min as number} max={max as number} value={val as number}
                    onChange={(e)=>(set as Function)(+e.target.value)} className="w-full" />
                </div>
              ))}
              <button className="w-full py-4 bg-secondary text-on-secondary rounded-xl font-label-caps text-label-caps hover:brightness-110 transition-all active:scale-95 shadow-lg shadow-secondary/20">
                Apply Changes
              </button>
            </div>

            <button className="w-full py-4 glass-panel rounded-xl font-label-caps text-label-caps text-primary hover:text-secondary flex items-center justify-center gap-2 transition-all">
              <span className="material-symbols-outlined">download</span>DOWNLOAD AVATAR (.GLB)
            </button>
          </aside>
        </div>

        {/* Brand size table */}
        <section className="mt-12 glass-panel rounded-2xl p-8">
          <div className="flex flex-col md:flex-row justify-between items-start md:items-center mb-8 gap-4">
            <div>
              <h2 className="font-headline-md text-primary mb-1">Global Fit Profile</h2>
              <p className="text-on-surface-variant font-body-md">Your calculated sizes across major fashion platforms.</p>
            </div>
            <span className="px-3 py-1 glass-panel rounded-full font-label-caps text-[10px] text-tertiary">ACCURACY: 98.4%</span>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left font-body-md">
              <thead>
                <tr className="border-b border-outline-variant/30">
                  {["Platform","Shirts","Trousers","Ethnic","Confidence"].map((h)=>(
                    <th key={h} className="pb-4 font-label-caps text-label-caps text-secondary uppercase">{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-outline-variant/10">
                {BRANDS.map((b)=>(
                  <tr key={b.name} className="hover:bg-white/5 transition-colors">
                    <td className="py-4 font-medium text-primary">{b.name}</td>
                    <td className="py-4 text-on-surface-variant">{b.shirt}</td>
                    <td className="py-4 text-on-surface-variant">{b.trousers}</td>
                    <td className="py-4 text-on-surface-variant">{b.ethnic}</td>
                    <td className="py-4">
                      <div className="w-24 h-1 bg-surface-container rounded-full overflow-hidden">
                        <div className="h-full bg-secondary" style={{ width:`${b.conf}%` }} />
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </main>
      <Footer />
    </div>
  );
}
