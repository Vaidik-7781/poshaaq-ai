"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { useUser } from "@clerk/nextjs";
import Image from "next/image";
import Link from "next/link";
import toast from "react-hot-toast";
import Navbar from "@/components/layout/Navbar";
import Footer from "@/components/layout/Footer";
import { suggestOutfit } from "@/lib/api";
import { usePoshaaqStore } from "@/store/poshaaqStore";
import type { Product } from "@/types";

const OCCASIONS = [
  {id:"college",   tag:"STREETWEAR", label:"College",   img:"https://lh3.googleusercontent.com/aida-public/AB6AXuB7MtN0j1ScQp6KJPa3llEWzjRzP30azU3jTFw34EGEPel2mbVGeqOTukLnYDsGamYgDh0P9sS0TRaY37Jlvc4nVur2Kmu_NId3p1f5XnzF6xovN0D0JX_7ZkNXiOK4Gg3MtKq1y_mvn1pvhZ3XJj3abbhwQbBOqiPyLje88SSulNVMYLU4qrIRpmrRDvP2CfiLm0HSdRkvp3IKbpf-M8rlROwW0pjLPLb4Yb0GRGADHfQKiSyIJXsa_Nl8w7tyHOiwfA8zfyu4inTw"},
  {id:"date_night",tag:"ELEGANCE",   label:"Date Night",img:"https://lh3.googleusercontent.com/aida-public/AB6AXuDW8EhKBcIcprlKox6bHaGebplYthL7HF8D82CzUMm7GO4TU8QMZPH5E6GaPLwoeJXADZZNbblmBFIatcPozhfFVU4GJsfRbDgBUW2IYb6ii6YXBKxqbhgDJuGw9ma0ygjFtpf4v-dmUUEbDkTrqidRrLWY71OQQm3BriiQnbH45GDCKfkvcNQB2MdV9zXvj1NDw53CZdbdowKm6vuIy1YO0OI63bCHsL4CtEtc6ZvwZUNNAn7At55-KLZ84iczO9turrhZzYqzJ1T2"},
  {id:"wedding",   tag:"COUTURE",    label:"Wedding",   img:"https://lh3.googleusercontent.com/aida-public/AB6AXuD1-YIhk04UepkOC4OS2iTrNNPBTv3tCMm3qn3OPd6p5IRlt5nNoEcCL2BmQd6pjdgh0Z9WIy5_iVuVr_uJZrGAP80a34zxtwHDTWZDFdxkNUSfL3d4I2MGUfoxKumyJRVf5kE79qNPThJEG8lRJ8hS2GmawYotHTDRoOoNnE14tDBcxd5FGUobee3Wa-l14baRZrYHxxIYyPS4Bxlb32ivpjJRWjwjEiesTzuHgiNE0YfwX_D21dkDdVh1h1IFpxS64f14TsJAwutQ"},
  {id:"gym",       tag:"ATHLEISURE", label:"Gym",       img:"https://lh3.googleusercontent.com/aida-public/AB6AXuDQkaLFCtdEEy0BKBzEPmIpVsZKuUa-F7yT2XrO4Z4PqPiVsTHHNzyqw3n3kF3ejJECLnkh1wotWU-9AwejJ2GO2a2hEZzFXXe8hzNM9gh0cSYrdAiPhcJzGbShsURWMCZUHPVC9WqGW0A8w_BZGc0_wD575SBuxRH11CqdYNI1kjuss9scTcTkelAv7Kd1gL9VwJ2fkTt4FRx1IuN4BF0vPSZkKGr0F95TBTya7UoehLfkv_EycvFv2scWyL7SIU5S7jykAXW7jLY6"},
  {id:"office",    tag:"TAILORED",   label:"Office",    img:"https://lh3.googleusercontent.com/aida-public/AB6AXuBEvHKW2HVivXJ6q2Legt4YyE7WF5F36SZEAXeL17HVKDQVi7a6LQC8V51WesVhGRBuwQeQQN15CsY0Gn2BzIXgFAxp1i96uBKaOXeYK4Ky_H9drjjbEL7RwnJ-QllpchE2HbP0UcjDmCCqNjP8LApuoJIL6LvziG78uZHUaoxE2srf2B1K6s-Dbex6k8QVZt4YvZl4HbRM3oPjCUmYv47nl1h8YJtMKJqVyuTSJFQtQ3y5cLNjGSgyyzDpxIDQlaNpsPCInNCHfE4C"},
  {id:"festival",  tag:"BOHEMIAN",   label:"Festival",  img:"https://lh3.googleusercontent.com/aida-public/AB6AXuAjdUrvvsBtghC0ASVr_FqJyUJ9CgexwnW2YRJgt0sy08g5udcvlI9e8yG6oFpCtLUPrZ_IVdFBid_5uvgy7wOH0PF3ZtVtYIrADDcnebh0T05RN7Vp88eX6yMVkRboEAiD0tq7oU85CdZK_eJs4XzHHD0btYK9aMNHU5wkDiImqXfLgjzrOH5xxjOw3OYUNm9XTqjbBITo9BE6J1bfzIb_bKCLgntrSQged1sOaA2MYlDQtOrKnelysLS1Dyvio34JZaw0GBQgqTPh"},
  {id:"party",     tag:"GLAMOUR",    label:"Party",     img:"https://lh3.googleusercontent.com/aida-public/AB6AXuABUBRNNMMwS0s4SDuReE33kzWqgKf4ADEuUg2MbLLTvF8uNiCcay3_6p9LnLwrr_ltXFD7EzuQkZFIjZTslrFFBWIJCaCQ3EOiD80PYV3Jdv6pY0_pFsKbh1kNL0LntoCbQTG0iYu5qoiZzXTR2cvauTyl_bVniwiCQY5p2WFCMli4EtYrm7T03U6nNbM6Tj_TZ6Pbh3bLZKhMucbuojwjcLioonqfKpK2E2l4DCtd6cOaqCGEFNQC3uUaL46VHhPbqkVQWUpelH9F"},
  {id:"travel",    tag:"COMFORT",    label:"Travel",    img:"https://lh3.googleusercontent.com/aida-public/AB6AXuD-bL4jBHgSi0Snp87toY6SXcnD7Vs6NOHTkrZWHGJfQqFAdiMPah1JP8u6ZvBkNB02wgm4noIB-ODjLIvLftthtoMPpTHThwXkyznPXZqUF5BU8vWqUnNCrxkYl9URgxm2tsyMzUR5d7zX2tnNl3m10dueYGAhn7aMLSwLDtHjDPYdhNfGcji4kS1lNYaalDfjImE"},
  {id:"beach",     tag:"RESORT",     label:"Beach",     img:"https://lh3.googleusercontent.com/aida-public/AB6AXuCuno64SusoXTuULX5P8lLT1p3VN09Oee4MImQ2kyUOO3JIva2ObIIdtczZ_5LUnLEHkuQ-jyob_cDfWM4sxz_z8GTDM6ZsDpvNRmESijU2BFLEB2XOtJptusTnr2QmspZHMKTKOGd8wmDVNjAr8ejqNoqY3pqhCoWbq_nXe6mQf9jJWwABKG8X75PXDNcWleqGUvI1Dxi2UPPeVtLw_GiXsGupZoyJ2-tSk1rStuJ3mLhTePa9ck3YdM0MdaDxJlqISTOXWU0OkikU"},
  {id:"formal",    tag:"BLACK TIE",  label:"Formal",    img:"https://lh3.googleusercontent.com/aida-public/AB6AXuDiJtCTLvIhKDZJ-w9CaMEyQT5Xe4Ywi8TABB-XObCEMuqMfrp_hGA7r03KDVTnhAfRbEa8hEBLsrU2Y-pAekij9FGS4_tBWfmU3Mek3GiiAqBeXEiPZFUeMBQXifByOIxU5eZDvekRwR3ffQZugEGW2R-gDD0XSw8No4xeyxnM0kZWPcVsi0uiIS97OF97XdwOQXI7_pTJlUiNPMe9c-P1DtWJQVIEXrwxWrtR_AYslggfDiC9H7_KsuxYk9d4cwhlhbak0CqkA8xB"},
];

const TIPS = [
  "Monochromatic layering in Digital Lavender creates an illusion of height for your frame.",
  "Swap heavy boots for sleek loafers to keep the Travel look sophisticated yet mobile.",
  "The oversized blazer trend works best when cinched at the waist with a thin leather belt.",
];

export default function StylistPage() {
  const router = useRouter();
  const { user } = useUser();
  const store = usePoshaaqStore();
  const [selected, setSelected] = useState("college");
  const [city, setCity] = useState("Mumbai");
  const [loadingOcc, setLoadingOcc] = useState<string | null>(null);

  const handleOccasionClick = async (occasionId: string) => {
    setSelected(occasionId);
    setLoadingOcc(occasionId);
    try {
      const res = await suggestOutfit({
        occasion: occasionId,
        gender: "male",
        city,
        measurements: store.userMeasurements || undefined,
      });
      const { suggestion, products } = res;
      store.clearItems();
      let added = 0;
      for (const id of [suggestion.top_id, suggestion.bottom_id, suggestion.shoes_id, suggestion.accessory_id]) {
        if (id && products[id]) {
          store.addItem(products[id] as Product);
          added++;
        }
      }
      if (added === 0) {
        toast.error("No matching products yet for this occasion");
        return;
      }
      toast.success(`${added} items selected — opening try-on`);
      router.push("/tryon");
    } catch (err: any) {
      toast.error(err?.response?.data?.detail || "Couldn't generate a suggestion. Try again.");
    } finally {
      setLoadingOcc(null);
    }
  };

  return (
    <div className="bg-background text-on-surface min-h-screen">
      <Navbar />

      {/* Right AI panel */}
      <aside className="fixed right-0 top-20 h-[calc(100vh-80px)] w-80 bg-surface-container/80 backdrop-blur-2xl border-l border-white/10 shadow-2xl hidden lg:flex flex-col p-6 gap-4 z-40">
        <div className="font-label-caps text-label-caps text-secondary mb-1">AI STYLIST</div>
        <div className="font-display-lg text-primary leading-none text-xl">Virtual Try-On</div>
        <div className="text-body-md text-on-surface-variant mt-1 opacity-70">Redefining digital couture.</div>
        <nav className="flex flex-col gap-2 mt-4">
          {[["accessibility_new","Body Scan",true],["texture","Fabric Texture",false],["light_mode","Lighting",false],["accessibility","Pose",false],["layers","Layering",false]].map(([icon,label,active])=>(
            <button key={label as string} className={`flex items-center gap-4 p-4 font-body-md rounded-xl transition-all ${active ? "bg-secondary text-on-secondary" : "text-on-surface hover:bg-white/5"}`}>
              <span className="material-symbols-outlined">{icon}</span><span>{label}</span>
            </button>
          ))}
        </nav>
        <div className="mt-auto pt-6">
          <Link href="/tryon">
            <button className="w-full py-4 bg-primary text-on-primary font-label-caps text-label-caps rounded-full hover:bg-secondary hover:text-on-secondary transition-all">
              Generate Look
            </button>
          </Link>
        </div>
      </aside>

      <main className="pt-24 pb-12 px-5 md:px-16 lg:mr-80 min-h-screen max-w-[1440px] mx-auto">
        {/* Hero */}
        <section className="mb-12">
          <h1 className="font-display-lg text-[40px] md:text-[64px] text-primary mb-4">
            Curated Style <span className="text-secondary italic">Intelligence</span>
          </h1>
          <p className="text-body-lg text-on-surface-variant max-w-2xl">
            Your personal AI stylist leverages real-time trend data, body metrics, and environmental factors to design your perfect silhouette.
          </p>
        </section>

        {/* Bento: weather + body type */}
        <section className="grid grid-cols-1 md:grid-cols-12 gap-6 mb-12">
          {/* Weather */}
          <div className="md:col-span-4 rounded-3xl p-8 flex flex-col justify-between min-h-[280px] relative overflow-hidden" style={{background:"rgba(202,190,255,0.05)",border:"1px solid rgba(202,190,255,0.2)",backdropFilter:"blur(20px)"}}>
            <div className="absolute top-0 right-0 w-32 h-32 bg-tertiary/10 blur-3xl -mr-10 -mt-10" />
            <div>
              <div className="flex justify-between items-start mb-6">
                <div>
                  <p className="font-label-caps text-label-caps text-secondary uppercase">Current Environment</p>
                  <h3 className="font-headline-md text-primary mt-1">{city}, IN</h3>
                </div>
                <span className="material-symbols-outlined text-4xl text-tertiary">partly_cloudy_day</span>
              </div>
              <div className="flex items-baseline gap-2 mb-4">
                <span className="text-5xl font-light text-primary">31°C</span>
                <span className="text-on-surface-variant">High Humidity</span>
              </div>
            </div>
            <div className="bg-surface-container/50 p-4 rounded-2xl border border-white/5">
              <p className="font-label-caps text-xs text-tertiary mb-2">FABRIC RECOMMENDATION</p>
              <p className="text-body-md text-on-surface">Premium <span className="text-tertiary font-medium">Linen &amp; Aerated Cotton</span> to maintain breathability.</p>
            </div>
          </div>

          {/* Body type */}
          <div className="md:col-span-8 glass-panel rounded-3xl p-8">
            <div className="grid md:grid-cols-2 gap-8">
              <div>
                <div className="flex items-center gap-2 mb-4">
                  <span className="material-symbols-outlined text-secondary">analytics</span>
                  <p className="font-label-caps text-label-caps text-secondary uppercase">Profile Analysis</p>
                </div>
                <h3 className="font-headline-md text-primary mb-4">Athletic <span className="text-on-surface-variant text-body-lg italic ml-2">Verified</span></h3>
                <div className="space-y-4">
                  {["Prioritize structured bottoms to balance broader shoulders and create a symmetrical visual line.",
                    "V-necklines are your power silhouettes — they elongate the torso.",
                    "Fuller trousers add necessary volume to the lower half for a balanced frame."].map((tip,i)=>(
                    <div key={i} className="flex gap-4">
                      <div className="w-8 h-8 rounded-full bg-secondary/20 flex items-center justify-center text-secondary shrink-0 text-sm">{i+1}</div>
                      <p className="text-body-md text-on-surface-variant">{tip}</p>
                    </div>
                  ))}
                </div>
                <div className="mt-4 flex items-center gap-2 p-3 bg-error/10 border border-error/20 rounded-xl">
                  <span className="material-symbols-outlined text-error text-sm">block</span>
                  <span className="text-xs font-label-caps text-error">AVOID: Heavy shoulder pads which widen the upper torso unnecessarily.</span>
                </div>
              </div>
              <div className="hidden md:block relative h-full min-h-[260px] rounded-2xl overflow-hidden border border-white/10">
                <Image src="https://lh3.googleusercontent.com/aida-public/AB6AXuCAdesgyDRyoj8fbwcspGD4vf7M3QP748PmHB809oEeOPrDHIaESErxVlfJwbjCJ1D_GWTib3n20ycBh05wNGce5kqMKaabAD96YSaw-4_o1PoAWUiyM76oFWtTnHerOaU1udScQEUduqxwX_mS-TwT6pbxW6SsvbFrTpMyMDnUM47ZbpILZkfk_A2RPOUAgQUi0Xknw3Rc3l7-_a8LODagVe3u3KUOmZVwNCFluXmvxSVrW9BLldcRYTYi9bEKLsvxqQrZAYP3CqIl" alt="Silhouette" fill className="object-cover" />
                <div className="absolute inset-0 bg-gradient-to-t from-background/80 to-transparent" />
                <div className="absolute bottom-4 left-4"><div className="text-[10px] font-label-caps text-secondary bg-background/50 backdrop-blur-md px-3 py-1 rounded-full">AI-OPTIMIZED SILHOUETTE</div></div>
              </div>
            </div>
          </div>
        </section>

        {/* Occasion cards */}
        <section className="mb-16">
          <div className="flex justify-between items-end mb-8">
            <div>
              <p className="font-label-caps text-label-caps text-secondary mb-2">SCENARIO SELECTOR</p>
              <h2 className="font-headline-md text-primary">Dressed for the Moment</h2>
            </div>
          </div>
          <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
            {OCCASIONS.map((occ)=>(
              <button key={occ.id} onClick={()=>handleOccasionClick(occ.id)} disabled={loadingOcc !== null}
                className={`group relative aspect-[3/4] rounded-2xl overflow-hidden cursor-pointer transition-all text-left disabled:opacity-60 ${selected===occ.id ? "ring-2 ring-secondary" : ""}`}>
                <Image src={occ.img} alt={occ.label} fill className="object-cover group-hover:scale-110 transition-transform duration-700" />
                <div className="absolute inset-0 bg-gradient-to-t from-background via-background/20 to-transparent opacity-80" />
                {loadingOcc === occ.id && (
                  <div className="absolute inset-0 bg-background/60 flex items-center justify-center">
                    <div className="w-8 h-8 border-3 border-secondary border-t-transparent rounded-full animate-spin" />
                  </div>
                )}
                <div className="absolute bottom-4 left-4">
                  <p className="font-label-caps text-[10px] text-secondary mb-1">{occ.tag}</p>
                  <h4 className="font-headline-md text-lg text-primary">{occ.label}</h4>
                </div>
              </button>
            ))}
          </div>
        </section>

        {/* Tips + Trending */}
        <div className="grid grid-cols-1 md:grid-cols-12 gap-6">
          <div className="md:col-span-5 flex flex-col gap-4">
            <div className="glass-panel p-6 rounded-3xl border-l-4 border-l-secondary">
              <div className="flex items-center gap-3 mb-4">
                <span className="material-symbols-outlined text-secondary" style={{fontVariationSettings:"'FILL' 1"}}>auto_awesome</span>
                <h3 className="font-headline-md text-xl text-primary">AI Stylist Advice</h3>
              </div>
              <ul className="space-y-4">
                {TIPS.map((tip,i)=>(
                  <li key={i} className="flex gap-4">
                    <span className="text-secondary font-label-caps pt-1 shrink-0">0{i+1}</span>
                    <p className="text-body-md text-on-surface">"{tip}"</p>
                  </li>
                ))}
              </ul>
            </div>
            <div className="bg-secondary p-6 rounded-3xl text-on-secondary flex items-center justify-between group cursor-pointer hover:shadow-[0_0_20px_rgba(202,190,255,0.4)] transition-all">
              <div>
                <h4 className="font-headline-md text-lg">New Trends Detected</h4>
                <p className="text-sm opacity-80">Industrial Chic is rising in Mumbai.</p>
              </div>
              <span className="material-symbols-outlined group-hover:translate-x-2 transition-transform">arrow_forward</span>
            </div>
          </div>

          <div className="md:col-span-7">
            <div className="flex justify-between items-center mb-4">
              <h3 className="font-headline-md text-xl text-primary">Trending Combinations</h3>
              <div className="flex gap-2">
                {["chevron_left","chevron_right"].map((icon)=>(
                  <button key={icon} className="w-8 h-8 rounded-full border border-white/10 flex items-center justify-center hover:bg-white/5"><span className="material-symbols-outlined text-sm">{icon}</span></button>
                ))}
              </div>
            </div>
            <div className="flex gap-4 overflow-x-auto pb-4">
              {[{title:"Urban Minimalist",sub:"Recommended for Office & After-hours",tags:["Tailored","Neutral"],img:"https://lh3.googleusercontent.com/aida-public/AB6AXuCoEFKTt2ZviilIrZ8a5UWe0P00gKxxvigLtWSynbZdOokmpsiU1TVEMw1aAsKpJkdAv1zo98HxkgRrt6EQjTatPFJ482WAZX52Bky9kTvS5Xe3J9khSPcC4-tNo12TKX7JPFgLQ61P1orCtYpqzvXmyReSflWHRnKdiBOxw8VZtZba6T0NK4T7Zy4EDU6cYJZTF4OiBERzkRkertGSOHLe5qK1z2n5Me7WjQJwhoHs5GL-2BBaCH8oGzM8HXgxA6nWQrI3gioAHg9A"},
                 {title:"Cyber-Chic Fusion",sub:"Popular for Art Festivals & Parties",tags:["Metallic","Avant-Garde"],img:"https://lh3.googleusercontent.com/aida-public/AB6AXuDy2_JuUiFPFQs_gZdeNvDorP-GCrrKAVMAEgRHa9WpxyAniwkNUn-gGfo7RkA0_T77O7RdQqdZ8fPVrkyH1pQxVfv3BLgk70NKTM_q-9aAz55HIZ7pWLc_qZrA3HEP0CucUvAckM9oiiWi_JmxytdAGtxJCe4i5SVSTLPUkS5nhMjSAX2-FURge8xhr088MyUHo8vx7LTKFn6MacPPXQB5h_RdtUbYDo1OJ67za5VtTkaW0rZkpogUUsZPTfaLwGTJAB5C7ZMTaXj1"}
                ].map((item)=>(
                <div key={item.title} className="min-w-[280px] glass-panel p-4 rounded-2xl">
                  <div className="aspect-square rounded-xl overflow-hidden mb-4 relative">
                    <Image src={item.img} alt={item.title} fill className="object-cover" />
                  </div>
                  <h5 className="text-primary font-medium">{item.title}</h5>
                  <p className="text-xs text-on-surface-variant mb-3">{item.sub}</p>
                  <div className="flex gap-2">
                    {item.tags.map((t)=>(
                      <span key={t} className="px-2 py-1 bg-white/5 text-[10px] rounded border border-white/10">{t}</span>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </main>

      <div className="fixed bottom-8 left-1/2 -translate-x-1/2 lg:left-[calc(50%-160px)] z-50">
        <Link href="/tryon">
          <button className="flex items-center gap-3 px-8 py-4 rounded-full bg-gradient-to-r from-background to-secondary text-on-secondary font-label-caps shadow-2xl border border-secondary/20 mint-glow hover:scale-105 active:scale-95 transition-all">
            <span className="material-symbols-outlined" style={{fontVariationSettings:"'FILL' 1"}}>camera</span>VIRTUAL TRY-ON
          </button>
        </Link>
      </div>
      <Footer />
    </div>
  );
}
