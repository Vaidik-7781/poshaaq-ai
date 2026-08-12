"use client";
import { useState } from "react";
import Image from "next/image";
import Link from "next/link";
import Navbar from "@/components/layout/Navbar";
import Footer from "@/components/layout/Footer";

const GARMENT_TYPES = [
  { id:"saree",    label:"SAREE",    img:"https://lh3.googleusercontent.com/aida-public/AB6AXuDYLh2Ya1G1eetszxlGV99YQySOdUb75repcesxHWNSEXzd16VInnCHHC_KHPJM0r1bBBmDOFBb-JMC9EMGhKmTmrxGbCFkMPMJi4bJeNtGFPMDPJJJPJPJPJJPJJPJJPJJP" },
  { id:"lehenga",  label:"LEHENGA",  img:"https://lh3.googleusercontent.com/aida-public/AB6AXuApkq05ZSaY2jIAtY4b_g-uVkou2YWmeQJhGW8C-rjYD3jcvqCISsLGRx5WthXRj_YBVyHcALWX-36k0WoWGv0ub-PG6HtSreSU6rnoxQzpW5GTozp-rHXIto8GWSJhjsYGpbvvogYJ9yl_c4rAxoYJQXCeBlKrYdXqIdbAMSGCpATqYiIiPGIwW95et6XV1IElJNsLRASGnl9mW-cVP_IaGvi2J5qRCUtSPcSzoJMD1tkAOkEteUrPDS8bQQa0HOzSGkoICgg0nPWH" },
  { id:"kurta",    label:"KURTA",    img:"https://lh3.googleusercontent.com/aida-public/AB6AXuBf7rabtPgzqs_1_TCMYPfBrInilQGjRBqqu3Pb8oDEJeah8soTPqZzxPpgppqAVbNb1RkdiEYLmin7ksfQvatZh_z7wmNVyXM7C7E01gf3RwpoXE9fLUajAx56bMHcwaGxpjYLggI_YSwPn1vj5PgBgItiHcC38C5L39D61qg9qqZzq3Zn6dSn_Hvc9zX-ZJ0PF2f7SDuE2AY6BALS4RcPF_lSdh9i43e_eLiG8ZmdQ1bCmr05Toes_keRa_PpMWBsrwkNuPyUMiAL" },
  { id:"sherwani", label:"SHERWANI", img:"https://lh3.googleusercontent.com/aida-public/AB6AXuCvoMx_ZZ30dHrxRx2-eRZ2db8Cpn1zOtIQEWRQa6Uu-YdFuyrKSeg-X-ZlqhgOmkgzqKT_tC9DronkFxL1X95D1e8aI5DUYUUbcM3T3cuQO9fUhLCSxuEzSQEzCpH_a3FQQ7ZX3CM8kdD0jCpny-iPkGmiIef1gPygqGg--P13hPZZMw4LQxBQ-LUpoIOamvGslyCBEE6zIaGCoG-8Hv_ZJY1JMY4NJ_E-HGfHbH97mxOkP-fuAVqRcHOloU0r_E_Ym8mpcSe7I9Pk" },
  { id:"salwar",   label:"SALWAR",   img:"https://lh3.googleusercontent.com/aida-public/AB6AXuBHwf_r72fBJkDieXmY0g7J4cLK_TKJO2gqcGk6hJtvg9MlXiwyK3mfLjYOOx8t9Kej285wrB2sqT7PC_gKj7KnDAJdUqJt8j9SHFTZ1ShluhQxgrTZw-6qTupwNCSU0zgzMpiY174cXX9GRCC-YLnf6Zkq4o5fuZvk2S-L_munTaqYDk8OOQhiGG12Q9Uy_gzbWsycTlM6YGczUo13riyB8oxU-fIyqkNLy7MvM7c-P7h7qlj0yc_ANEEMhuVRB-Pl25FmC5DT0Flq" },
  { id:"anarkali", label:"ANARKALI", img:"https://lh3.googleusercontent.com/aida-public/AB6AXuArf3rSsUQ2JAyQvCdoCG4YCQq3wG3sVJNlUwxrYwea_x2wcxznYytsGPEy52cIkVgpGlfHL04U8yqWAd50vrbFfwAOuYPqCQ_VtsEKaqVB8GZbIIa2P_D1eARUvUNOFcVwxK4og4_1-kFg7zuPr7sPRrLn9U60J30K7On6N1UT4PyXkFLuw4xK3z8YsyVhTYC6ir3LGrMRiVQr_CIzV64PBxGJyRupzeR_zIrYYP0Q_8X7rzEriv2f5ZD22ckM9UUPKa8Lxb9Y4Qre" },
];

const DRAPING_STYLES = ["NIVI","BENGALI","GUJARATI","MAHARASHTRIAN","KERALA"];

const PRODUCTS = [
  { name:"Midnight Banarasi Silk", sub:"Heritage Collection", price:"₹42,000", img:"https://lh3.googleusercontent.com/aida-public/AB6AXuAgjklZwULjTlYxddwnUMF6Mc1xmGWdK2_Ssi0l42nG9rHt03ztMojxl9XHtNYVipVRoFsxa71C4GyRMpggJ64Ss7YJYzBYZMO-UgYqsOKzAUI4Tq7Gje9Ebqc9oOmvt3ZO_wFmDcccYQWWiNR3KttPNMH5GPC93uFM6JB3-xa1fOjarM96QMijV7GJ5RWDZOZzdQ6dmJ4aJEUcrpT4Z5-B9aa2lmsdU6_4rDNzKyPVTCSL62SF7c6vNOWg9J56yQJllfome6oDMjha" },
  { name:"Abstract Ivory Sherwani", sub:"Modernist Menswear", price:"₹58,500", img:"https://lh3.googleusercontent.com/aida-public/AB6AXuC-Ta-Yw-iEaB2Gb4IVK0PUmDvpLszKWmr8pCp_EK4dI45dD2euJb4aRtfaK8vPISyuUVzzNANcx0yfL7GlHLwBwnv8sV7rqBfOQMl0IYJ9cTdmWp6wJR2O9reuKF5Y4tCiWOcR9hxdQHyVvDRGH8ayAqr5p-YHb3l9fVLMfC9-qa_M18IAbb6E9Zn6JzdpQFm0shXIRohHjCF4_Drntiwbu9-jhsw5ra4PHBwTwmglN-4BPacd96b-lDnFqB3mipJzOGQh5l512mXR" },
  { name:"Peacock Velvet Lehenga", sub:"Bridal Collection", price:"₹1,25,000", img:"https://lh3.googleusercontent.com/aida-public/AB6AXuDSKai3scM3wmCsZ6sRvBa4DYH1GGAKQrz_A8-smbcxnksgAfVQnOwt3oEqDTNzF4A6V98jBrDq0sfH4dcdNAGBc24CYfoD45O5g6l9yKMWlmS6ube702weppFRbi-9WMCpTp5qiDtEbcfTJI05SNUFT0fDBcg7zFwlnBpe9jqTHRnIpyHi8x9HT0CoSW3V-QqLN4Uf_X_BQfq0nFHtlBi7vvt_Ft_PDlfDVWrurUaojLE0AKr8kr3B2yLX-EQcQ8rzxRM51JDjrwiO" },
  { name:"Pastel Chikankari Anarkali", sub:"Summer Soiree", price:"₹24,900", img:"https://lh3.googleusercontent.com/aida-public/AB6AXuA0eQBn42g2K_iOmPb4KMrqPT6DR29th3cAnZS_02Kusk-sePYwsLZ50wRVcJsSOkR9TZKeoPLhCqJLROZiPwKYvm3GPhD38H_Rvmd5RSNcMuYpb5HCOde9Gr7fAKs7m2ncgbeJrPNQZQpw_7wF2lmeVX8bachFeSHKQKmmYqdG2NIdvgy7etdlfJVnOIV22-foVn-eHw0NZUQZA8pvpxawkZWhI-Y6FFSZS7U-VCNYnBYzIl82ar9Wg__b53-ocNsQpuMMqF0yylLt" },
];

export default function EthnicPage() {
  const [activeType, setActiveType] = useState("saree");
  const [drapingStyle, setDrapingStyle] = useState("NIVI");

  return (
    <div className="bg-background text-on-surface min-h-screen">
      <Navbar />
      <main className="pt-24 pb-20 overflow-x-hidden">
        {/* Hero */}
        <section className="relative h-[600px] md:h-[820px] flex items-center px-5 md:px-16 mb-16 overflow-hidden">
          <div className="absolute inset-0 z-0">
            <Image src="https://lh3.googleusercontent.com/aida-public/AB6AXuC969piV1vCwHA9HpYOHbwfE2blJdH8IYDroxgzNE-WTkJd3MDXfmX8gGhZD7M2KN7dIAmNNsAvFtcUbNJpfi3HcxD4AwTLvoyw7XPKVNefhABHaSWPAkRNwrKuBPmWJt3HO5Jtze2J8jynhoHeU5x1QqMmhR5MDY0j4X47v7UOJxQaIqsQaghhKv5hei2vS8kBq_HeGZ5GIySLDApNgGWp7KRkYqNUkzqjQKSMrCmCI3qXI4_huIeIP6koS6h8f8Iz-SGiZl7WW9i7" alt="Ethnic Hero" fill className="object-cover brightness-50" />
            <div className="absolute inset-0 bg-gradient-to-r from-background via-background/40 to-transparent" />
          </div>
          <div className="relative z-10 max-w-3xl">
            <span className="font-label-caps text-secondary tracking-widest mb-4 block">PREMIUM VIRTUAL COUTURE</span>
            <h1 className="font-display-lg text-[40px] md:text-[64px] text-on-background leading-tight mb-8">
              Try <span className="text-tertiary italic">Sarees</span>, Lehengas &amp; More
            </h1>
            <p className="font-body-lg text-on-surface-variant max-w-xl mb-10 leading-relaxed">
              Our neural drape engine simulates the weight, fold, and movement of heritage fabrics on your unique digital twin.
            </p>
            <div className="flex flex-wrap gap-4">
              <Link href="/tryon">
                <button className="btn-primary">START TRY-ON</button>
              </Link>
              <button className="btn-outline">VIEW LOOKBOOK</button>
            </div>
          </div>
        </section>

        {/* Garment type selector */}
        <section className="px-5 md:px-16 mb-20 max-w-[1440px] mx-auto">
          <div className="flex flex-col gap-12">
            <div className="grid grid-cols-3 md:grid-cols-6 gap-4">
              {GARMENT_TYPES.map((g) => (
                <div key={g.id} onClick={() => setActiveType(g.id)}
                  className={`group relative aspect-[3/4] rounded-2xl overflow-hidden glass-panel cursor-pointer transition-all ${activeType===g.id ? "ring-2 ring-secondary" : "hover:border-secondary/50"}`}>
                  <div className="absolute inset-0 bg-surface-container-high" />
                  <div className="absolute inset-0 bg-gradient-to-t from-background/90 to-transparent flex flex-col justify-end p-4">
                    <span className="font-label-caps text-white text-xs">{g.label}</span>
                  </div>
                  {activeType===g.id && (
                    <div className="absolute top-2 right-2 w-5 h-5 bg-secondary rounded-full flex items-center justify-center">
                      <span className="material-symbols-outlined text-on-secondary text-[12px]">check</span>
                    </div>
                  )}
                </div>
              ))}
            </div>

            {/* Draping styles */}
            {activeType === "saree" && (
              <div className="bg-surface-container p-8 rounded-3xl border border-white/5">
                <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-6 mb-8">
                  <div>
                    <h2 className="font-headline-md text-on-surface mb-2">Neural Draping Styles</h2>
                    <p className="text-on-surface-variant text-sm">Select a regional draping technique for your avatar.</p>
                  </div>
                  <div className="flex gap-2 p-1 bg-background rounded-full border border-outline/20 overflow-x-auto">
                    {DRAPING_STYLES.map((s) => (
                      <button key={s} onClick={() => setDrapingStyle(s)}
                        className={`px-5 py-2 rounded-full font-label-caps text-xs whitespace-nowrap transition-all ${drapingStyle===s ? "bg-secondary text-on-secondary" : "text-on-surface-variant hover:text-primary"}`}>
                        {s}
                      </button>
                    ))}
                  </div>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
                  {[["settings_accessibility","Modern Nivi","The classic 6-yard fold"],["unfold_more","Box Pleats","Structured & Geometric"],["all_inclusive","Seedha Pallu","Traditional Front Drape"],["waves","Fluid Bengali","Loose hand-pleated style"]].map(([icon,title,sub])=>(
                    <div key={title} className="flex items-center gap-4 p-4 glass-panel rounded-2xl cursor-pointer hover:bg-white/5 transition-all group">
                      <div className="w-16 h-16 rounded-xl bg-surface-variant flex items-center justify-center group-hover:bg-tertiary/20 transition-colors shrink-0">
                        <span className="material-symbols-outlined text-tertiary">{icon}</span>
                      </div>
                      <div>
                        <span className="block font-label-caps text-on-surface text-sm">{title}</span>
                        <span className="text-xs text-on-surface-variant">{sub}</span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </section>

        {/* Wedding + Festival */}
        <section className="mb-20">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-px bg-outline-variant/30">
            {[
              { tag:"Curation", color:"text-tertiary", label:"The Wedding Edit", desc:"From regal Sherwanis to bridal Lehengas, discover couture that defines the most sacred moments.", cta:"EXPLORE CEREMONY", img:"https://lh3.googleusercontent.com/aida-public/AB6AXuAe5-BipaZLWDdVFTTUHNV1bUUBCwWiZ7LZavZO4TmrsK6qps9f3DsfA84E7zAcPlRAHdHYF9fOq2HJzxh1wn-wGbDWtKeaoGOpWndmJ7c5CFe1h7XmwkVBcAa68EeuLcqkdbpYdkWHNJhj34RWmQ7yDVd2ZMv_TD8GF9Zz2btdCsw_dBiQSG1R2ISpiY04Nn1S1-5fqm9ErGIAP-3k2RLaJSVQqkALrEcv5hnj8e8YE-JZxH1xKC9go8JdNMQ67p3h35uZ9V_FIyFx" },
              { tag:"Celebration", color:"text-secondary", label:"Festive Radiance", desc:"Dazzle in Diwali silk or Eid brocades. Lightweight luxury crafted for joyous movement.", cta:"EXPLORE FESTIVAL", img:"https://lh3.googleusercontent.com/aida-public/AB6AXuAWY_DvsY0FeSLm9jCM9R7UhI8sjqeJHEaeAU047_ieaCXz-E_PEny7rGri0K8uykXhDVvDvownlqvjFLk5fQL49lmwVRKzwtn88wMLhMye805N3Oy495lcHHypwlZNI5Iynd9BY1u8KtXUHka1KO26s3GKc-S_ck1aQGgYu82gO4DtwcWTwi_GfxCrW00gpNjDNxXrE4KpvyRfRrPstNhBxjeUIKZDZjZQQwpmF71NOo4DXWt7rS5aKhWYVQphtUc2fNn-2vPmuh9A" },
            ].map((section) => (
              <div key={section.label} className="relative h-[500px] overflow-hidden group">
                <Image src={section.img} alt={section.label} fill className="object-cover grayscale-[0.2] group-hover:grayscale-0 group-hover:scale-105 transition-all duration-1000" />
                <div className="absolute inset-0 bg-gradient-to-t from-background via-transparent to-transparent" />
                <div className="absolute bottom-12 left-12 right-12">
                  <span className={`font-label-caps mb-2 block ${section.color}`}>{section.tag}</span>
                  <h2 className="font-display-lg text-headline-md mb-6">{section.label}</h2>
                  <p className="text-on-surface-variant mb-8 max-w-sm text-sm">{section.desc}</p>
                  <Link href="/catalog?category=ethnic">
                    <button className="flex items-center gap-2 font-label-caps text-sm tracking-widest text-primary border-b border-primary/20 pb-2 hover:border-primary transition-all">
                      {section.cta} <span className="material-symbols-outlined text-sm">arrow_forward</span>
                    </button>
                  </Link>
                </div>
              </div>
            ))}
          </div>
        </section>

        {/* Products */}
        <section className="px-5 md:px-16 mb-24 max-w-[1440px] mx-auto">
          <div className="flex justify-between items-end mb-12">
            <div>
              <h2 className="font-headline-md text-on-surface mb-2">New Arrivals</h2>
              <p className="text-on-surface-variant text-sm">The latest digital couture drops from India's master artisans.</p>
            </div>
            <Link href="/catalog?category=ethnic">
              <button className="font-label-caps text-sm text-secondary hover:underline">VIEW ALL</button>
            </Link>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
            {PRODUCTS.map((p) => (
              <div key={p.name} className="group cursor-pointer">
                <div className="relative aspect-[3/4] rounded-2xl overflow-hidden mb-4 bg-surface-container">
                  <Image src={p.img} alt={p.name} fill className="object-cover group-hover:scale-105 transition-transform duration-500" />
                  <div className="absolute top-4 right-4 flex flex-col gap-2 opacity-0 group-hover:opacity-100 transition-opacity">
                    <button className="w-10 h-10 rounded-full bg-white/10 backdrop-blur-md flex items-center justify-center hover:bg-white/20">
                      <span className="material-symbols-outlined text-white text-sm">favorite</span>
                    </button>
                  </div>
                  <div className="absolute bottom-4 left-4">
                    <span className="px-3 py-1 bg-tertiary text-on-tertiary text-[10px] font-label-caps rounded-full">TRY ON READY</span>
                  </div>
                </div>
                <h3 className="font-body-md font-semibold text-on-surface">{p.name}</h3>
                <p className="text-sm text-on-surface-variant mb-1">{p.sub}</p>
                <span className="font-label-caps text-secondary text-sm">{p.price}</span>
              </div>
            ))}
          </div>
        </section>
      </main>

      <div className="fixed bottom-8 left-1/2 -translate-x-1/2 z-40">
        <Link href="/tryon">
          <button className="px-8 py-4 bg-gradient-to-r from-secondary-container to-secondary text-on-secondary rounded-full flex items-center gap-3 font-label-caps tracking-widest shadow-2xl hover:scale-105 active:scale-95 transition-all animate-pulse-mint">
            <span className="material-symbols-outlined">auto_fix_high</span>ACTIVATE AI STYLIST
          </button>
        </Link>
      </div>
      <Footer />
    </div>
  );
}
