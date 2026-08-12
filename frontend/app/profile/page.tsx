"use client";
import { useState } from "react";
import { useUser } from "@clerk/nextjs";
import Navbar from "@/components/layout/Navbar";
import Footer from "@/components/layout/Footer";
import Link from "next/link";

const HISTORY = [
  { brand:"Midnight Silk", cat:"Outerwear", size:"EU 50", fit:"Perfect",  score:95, color:"bg-tertiary" },
  { brand:"Classic Ivory", cat:"Shirts",    size:"L",     fit:"Relaxed",  score:80, color:"bg-secondary" },
  { brand:"Levi's",        cat:"Trousers",  size:"32/34", fit:"Perfect",  score:92, color:"bg-tertiary" },
];
const COLORS = ["#121412","#E5E2E1","#CABEFF","#A3D0BF","#8D5524"];
const BRANDS = ["Rick Owens","Issey Miyake","Jil Sander","Y-3","Fabindia"];

export default function ProfilePage() {
  const { user } = useUser();
  const [height, setHeight] = useState(182);
  const [weight, setWeight] = useState(76);
  const [inseam, setInseam] = useState(82);
  const [shoulder, setShoulder] = useState(44);
  const [chest, setChest] = useState(98);
  const [selBrand, setSelBrand] = useState("Jil Sander");
  const [favColor, setFavColor] = useState("#CABEFF");

  return (
    <div className="bg-background text-on-surface min-h-screen">
      <Navbar />

      {/* Right AI panel */}
      <aside className="fixed right-0 top-20 h-[calc(100vh-80px)] w-80 bg-surface-container/80 backdrop-blur-2xl border-l border-white/10 shadow-2xl hidden xl:flex flex-col p-6 gap-4 z-40">
        <div className="font-label-caps text-label-caps text-secondary mb-1">AI STYLIST</div>
        <div className="font-body-md text-on-surface-variant">Virtual Try-On Engine</div>
        <nav className="flex flex-col gap-2 mt-4">
          {[["accessibility_new","Body Scan",false],["texture","Fabric Texture",false],["light_mode","Lighting",false],["accessibility","Pose",true],["layers","Layering",false]].map(([icon,label,active])=>(
            <button key={label as string} className={`flex items-center gap-4 p-4 rounded-xl transition-all ${active ? "bg-secondary text-on-secondary" : "text-on-surface hover:bg-white/5"}`}>
              <span className="material-symbols-outlined">{icon}</span><span className="font-body-md">{label}</span>
            </button>
          ))}
        </nav>
        <div className="mt-auto pt-6 border-t border-outline-variant/30">
          <Link href="/tryon">
            <button className="w-full py-4 bg-secondary text-on-secondary rounded-xl font-label-caps text-label-caps ai-glow hover:brightness-110 active:scale-95 transition-all">
              Generate Look
            </button>
          </Link>
        </div>
      </aside>

      <main className="pt-24 pb-12 px-5 md:px-16 xl:mr-80 max-w-[1440px] mx-auto space-y-6">
        {/* Profile header */}
        <section className="flex flex-col md:flex-row gap-6 items-start md:items-end">
          <div className="relative group">
            <div className="w-32 h-32 md:w-48 md:h-48 rounded-xl overflow-hidden glass-panel border border-primary/20 bg-surface-container flex items-center justify-center">
              {user?.imageUrl ? (
                <img src={user.imageUrl} alt="Profile" className="w-full h-full object-cover" />
              ) : (
                <span className="material-symbols-outlined text-[80px] text-on-surface-variant">person</span>
              )}
            </div>
            <button className="absolute bottom-2 right-2 p-2 bg-secondary text-on-secondary rounded-lg shadow-xl active:scale-90 transition-transform">
              <span className="material-symbols-outlined text-sm">edit</span>
            </button>
          </div>
          <div className="flex-1 space-y-2">
            <div className="flex items-center gap-3">
              <h1 className="font-headline-md text-headline-md text-primary">{user?.fullName || "Fashion Enthusiast"}</h1>
              <span className="px-2 py-0.5 bg-tertiary-container text-on-tertiary-container font-label-caps text-[10px] rounded uppercase">Icon Member</span>
            </div>
            <p className="font-body-lg text-on-surface-variant">{user?.primaryEmailAddress?.emailAddress || "member@poshaaq.ai"}</p>
            <div className="flex gap-8 pt-4">
              {[["42","Try-Ons"],["18","Saved"],["09","Wardrobe"]].map(([v,l])=>(
                <div key={l} className="text-center">
                  <p className="font-display-lg text-headline-md text-secondary">{v}</p>
                  <p className="font-label-caps text-label-caps uppercase text-on-surface-variant">{l}</p>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Bento grid */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          {/* Left: body + measurements */}
          <div className="lg:col-span-8 grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Silhouette */}
            <div className="glass-panel rounded-xl p-8 flex flex-col items-center justify-center relative overflow-hidden min-h-[400px]">
              <h3 className="absolute top-6 left-6 font-label-caps text-label-caps text-primary/60 uppercase">Live Silhouette</h3>
              <div className="relative h-[300px] w-[160px] flex items-center justify-center">
                <div className="w-full h-full opacity-30 flex items-center justify-center">
                  <span className="material-symbols-outlined text-[220px] text-outline">accessibility_new</span>
                </div>
                {[["15%","SHOULDER 44cm"],["25%","CHEST 98cm"],["35%","WAIST 82cm"],["45%","HIP 94cm"]].map(([top,label])=>(
                  <div key={label} className="absolute right-0 flex items-center gap-1" style={{top}}>
                    <div className="w-2 h-2 rounded-full bg-tertiary" />
                    <span className="font-label-caps text-[9px] text-tertiary whitespace-nowrap">{label}</span>
                  </div>
                ))}
              </div>
              <button className="mt-4 font-label-caps text-label-caps bg-secondary/10 text-secondary border border-secondary/30 px-6 py-3 rounded-full hover:bg-secondary hover:text-on-secondary transition-all flex items-center gap-2">
                <span className="material-symbols-outlined text-sm">view_in_ar</span>Recalibrate
              </button>
            </div>

            {/* Measurements form */}
            <div className="glass-panel rounded-xl p-8 space-y-5">
              <h3 className="font-headline-md text-[22px] text-primary">Dimensions</h3>
              <div className="grid grid-cols-2 gap-4">
                {[["Height (cm)",height,setHeight,140,210],["Weight (kg)",weight,setWeight,40,150]].map(([l,v,s,mn,mx])=>(
                  <div key={l as string} className="space-y-1">
                    <label className="font-label-caps text-[10px] text-on-surface-variant uppercase">{l}</label>
                    <input type="number" value={v as number} onChange={(e)=>(s as Function)(+e.target.value)} min={mn as number} max={mx as number}
                      className="w-full bg-white/5 border border-white/10 rounded-lg p-3 text-on-surface focus:border-tertiary focus:ring-1 focus:ring-tertiary outline-none transition-all" />
                  </div>
                ))}
              </div>
              <div className="space-y-1">
                <label className="font-label-caps text-[10px] text-on-surface-variant uppercase">Inseam</label>
                <input type="range" min={65} max={100} value={inseam} onChange={(e)=>setInseam(+e.target.value)} className="w-full" />
                <div className="flex justify-between text-[10px] font-label-caps text-on-surface-variant">
                  <span>Short</span><span>{inseam}cm</span><span>Long</span>
                </div>
              </div>
              <div className="grid grid-cols-2 gap-4">
                {[["Shoulder",shoulder,setShoulder],["Chest",chest,setChest]].map(([l,v,s])=>(
                  <div key={l as string} className="space-y-1">
                    <label className="font-label-caps text-[10px] text-on-surface-variant uppercase">{l}</label>
                    <input type="text" defaultValue={`${v} cm`}
                      className="w-full bg-white/5 border border-white/10 rounded-lg p-3 text-on-surface focus:border-tertiary outline-none transition-all" />
                  </div>
                ))}
              </div>
              <button className="w-full bg-primary text-on-primary py-4 rounded-xl font-label-caps text-label-caps uppercase tracking-widest hover:bg-surface-tint transition-colors active:scale-[0.98]">
                Update Biometrics
              </button>
            </div>

            {/* Size history */}
            <div className="md:col-span-2 glass-panel rounded-xl overflow-hidden">
              <div className="p-6 border-b border-white/5 flex justify-between items-center">
                <h3 className="font-headline-md text-[22px] text-primary">Fit Archives</h3>
                <span className="material-symbols-outlined text-on-surface-variant cursor-pointer hover:text-primary">filter_list</span>
              </div>
              <div className="overflow-x-auto">
                <table className="w-full text-left font-body-md">
                  <thead className="bg-white/5">
                    <tr>{["Brand","Category","Size","Fit Score","Action"].map((h)=>(
                      <th key={h} className="px-6 py-4 font-label-caps text-[10px] text-on-surface-variant uppercase">{h}</th>
                    ))}</tr>
                  </thead>
                  <tbody className="divide-y divide-white/5">
                    {HISTORY.map((row)=>(
                      <tr key={row.brand} className="hover:bg-white/5 transition-colors">
                        <td className="px-6 py-4 font-medium text-primary">{row.brand}</td>
                        <td className="px-6 py-4 text-on-surface-variant">{row.cat}</td>
                        <td className="px-6 py-4 font-label-caps">{row.size}</td>
                        <td className="px-6 py-4">
                          <div className="flex items-center gap-2">
                            <div className="h-1 w-16 bg-surface-variant rounded-full overflow-hidden">
                              <div className={`h-full ${row.color}`} style={{width:`${row.score}%`}} />
                            </div>
                            <span className={`text-[12px] ${row.color.replace("bg-","text-")}`}>{row.fit}</span>
                          </div>
                        </td>
                        <td className="px-6 py-4 text-right">
                          <span className="material-symbols-outlined text-on-surface-variant cursor-pointer hover:text-primary">more_vert</span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>

          {/* Right: style + account */}
          <div className="lg:col-span-4 space-y-6">
            <div className="glass-panel rounded-xl p-8 space-y-6">
              <h3 className="font-headline-md text-[22px] text-primary">Style DNA</h3>
              <div className="space-y-3">
                <label className="font-label-caps text-[10px] text-on-surface-variant uppercase">Favourite Palette</label>
                <div className="flex gap-3">
                  {COLORS.map((c)=>(
                    <button key={c} onClick={()=>setFavColor(c)}
                      className={`w-10 h-10 rounded-full transition-transform active:scale-90 ${favColor===c ? "ring-2 ring-secondary ring-offset-2 ring-offset-background scale-110" : "ring-2 ring-white/10"}`}
                      style={{background:c}} />
                  ))}
                  <button className="w-10 h-10 rounded-full flex items-center justify-center border border-white/10 text-on-surface-variant hover:border-primary cursor-pointer transition-all">
                    <span className="material-symbols-outlined text-sm">add</span>
                  </button>
                </div>
              </div>
              <div className="space-y-3">
                <label className="font-label-caps text-[10px] text-on-surface-variant uppercase">Preferred Labels</label>
                <div className="flex flex-wrap gap-2">
                  {BRANDS.map((b)=>(
                    <span key={b} onClick={()=>setSelBrand(b)}
                      className={`px-4 py-2 rounded-full text-sm cursor-pointer border transition-all ${selBrand===b ? "bg-secondary text-on-secondary border-secondary" : "bg-white/5 text-on-surface border-white/10 hover:border-secondary"}`}>
                      {b}
                    </span>
                  ))}
                </div>
              </div>
              <div className="space-y-3">
                <label className="font-label-caps text-[10px] text-on-surface-variant uppercase">Aesthetic Lean</label>
                {[["Minimalism",85,"bg-primary"],["Techwear",60,"bg-tertiary"]].map(([label,pct,col])=>(
                  <div key={label as string}>
                    <div className="flex justify-between text-[12px] mb-1">
                      <span className="text-on-surface-variant">{label}</span>
                      <span className="text-primary">{pct}%</span>
                    </div>
                    <div className="h-1.5 w-full bg-surface-variant rounded-full overflow-hidden">
                      <div className={`h-full ${col}`} style={{width:`${pct}%`}} />
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="glass-panel rounded-xl p-8 space-y-4">
              <h3 className="font-headline-md text-[22px] text-primary">Governance</h3>
              {[["lock","Change Password"],["notifications","Preferences"]].map(([icon,label])=>(
                <button key={label} className="w-full flex items-center justify-between p-4 bg-white/5 rounded-xl hover:bg-white/10 transition-all group">
                  <div className="flex items-center gap-4">
                    <span className="material-symbols-outlined text-on-surface-variant group-hover:text-primary">{icon}</span>
                    <span className="text-on-surface group-hover:text-primary transition-colors">{label}</span>
                  </div>
                  <span className="material-symbols-outlined text-on-surface-variant text-sm">chevron_right</span>
                </button>
              ))}
              <div className="pt-4 border-t border-white/5">
                <button className="w-full flex items-center gap-4 p-4 text-error hover:bg-error/10 rounded-xl transition-all">
                  <span className="material-symbols-outlined">delete_forever</span>
                  <span className="font-label-caps text-label-caps uppercase">Terminate Account</span>
                </button>
              </div>
            </div>
          </div>
        </div>
      </main>

      <div className="fixed bottom-8 left-1/2 -translate-x-1/2 xl:left-[calc(50%-160px)] z-50">
        <Link href="/tryon">
          <button className="flex items-center gap-3 px-8 py-4 bg-gradient-to-r from-surface-container-highest to-secondary rounded-full text-on-secondary font-label-caps shadow-2xl hover:scale-105 active:scale-95 transition-all ai-glow">
            <span className="material-symbols-outlined" style={{fontVariationSettings:"'FILL' 1"}}>shutter_speed</span>
            Begin Virtual Try-On
          </button>
        </Link>
      </div>
      <Footer />
    </div>
  );
}
