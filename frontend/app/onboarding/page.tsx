"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { useUser } from "@clerk/nextjs";
import { useDropzone } from "react-dropzone";
import Image from "next/image";
import Link from "next/link";
import toast from "react-hot-toast";
import { upsertProfile, createAvatar, acceptConsent } from "@/lib/api";
import ConsentModal from "@/components/common/ConsentModal";

const BACKEND_URL = process.env.NEXT_PUBLIC_BACKEND_URL || "http://localhost:8000";
const STEPS = ["UPLOAD","FIT","STYLE","LOCAL"];
const LOGO = "https://drive.google.com/uc?export=view&id=1Dm-a9-q71JXS2yxoDOAkVDXydEMsNJeH";
const AESTHETICS = ["MINIMALIST","AVANT-GARDE","STREETWEAR","TECHWEAR","LUXURY FORMAL","ATHLEISURE"];

export default function OnboardingPage() {
  const router = useRouter();
  const { user } = useUser();
  const [step, setStep] = useState(1);
  const [loading, setLoading] = useState(false);
  const [loadingPhase, setLoadingPhase] = useState(0);
  const [height, setHeight] = useState(175);
  const [weight, setWeight] = useState(70);
  const [gender, setGender] = useState("male");
  const [aesthetic, setAesthetic] = useState("MINIMALIST");
  const [city, setCity] = useState("");

  // ── Real photo upload state ──────────────────────────────────────────
  const [photoFile, setPhotoFile] = useState<File | null>(null);
  const [photoPreview, setPhotoPreview] = useState<string | null>(null);
  const [showConsent, setShowConsent] = useState(false);
  const [photoConsented, setPhotoConsented] = useState(false);

  const onDropPhoto = (accepted: File[]) => {
    if (!accepted.length) return;
    const file = accepted[0];
    setPhotoFile(file);
    setPhotoPreview(URL.createObjectURL(file));
    setShowConsent(true);
    setPhotoConsented(false);
  };

  const { getRootProps: getPhotoRootProps, getInputProps: getPhotoInputProps, isDragActive } = useDropzone({
    onDrop: onDropPhoto,
    accept: { "image/jpeg": [], "image/png": [], "image/webp": [] },
    maxFiles: 1,
    maxSize: 10 * 1024 * 1024,
  });

  const handleConsentAccept = () => {
    setShowConsent(false);
    setPhotoConsented(true);
    toast.success("Photo ready — continue to next step");
  };

  const handleConsentCancel = () => {
    setShowConsent(false);
    setPhotoFile(null);
    if (photoPreview) URL.revokeObjectURL(photoPreview);
    setPhotoPreview(null);
  };

  const progress = ((step - 0.5) / 4) * 100;

  /**
   * Real avatar pipeline, run once all onboarding inputs are collected:
   *   1. Upload photo file → get stored URL
   *   2. Record consent against that URL
   *   3. Call /avatar/create with final measurements
   *   4. Save profile
   */
  const finalize = async () => {
    setStep(5);
    setLoading(true);
    setLoadingPhase(0);

    if (!user) {
      toast.error("Please sign in to continue");
      router.push("/auth/login");
      return;
    }

    try {
      let avatarPhotoUrl: string | null = null;

      if (photoFile && photoConsented) {
        // Step: upload
        const formData = new FormData();
        formData.append("file", photoFile);
        formData.append("user_id", user.id);
        formData.append("category", "person_photo");
        formData.append("remove_bg", "false");

        const uploadRes = await fetch(`${BACKEND_URL}/wardrobe/upload`, { method: "POST", body: formData });
        if (!uploadRes.ok) throw new Error("Photo upload failed");
        const uploadData = await uploadRes.json();
        avatarPhotoUrl = uploadData.image_url;

        // Step: consent (record against the real stored URL)
        await acceptConsent(user.id, avatarPhotoUrl!);

        setLoadingPhase(1); // → BUILDING AVATAR
        await createAvatar(avatarPhotoUrl!, { height_cm: height, weight_kg: weight }, user.id);
      } else {
        // no photo provided — skip avatar creation but don't block onboarding
        setLoadingPhase(1);
        await new Promise((r) => setTimeout(r, 800));
      }

      setLoadingPhase(2); // → READY
      await upsertProfile({ user_id: user.id, gender, height_cm: height, weight_kg: weight, city: city || undefined });

      await new Promise((r) => setTimeout(r, 600));
      router.push("/tryon");
    } catch (err: any) {
      toast.error(err?.message || "Setup failed — you can retry from your Profile page");
      setLoading(false);
      router.push("/tryon"); // don't trap the user — let them proceed and retry avatar later
    }
  };

  const nodeClass = (n: number) =>
    n < step ? "w-10 h-10 rounded-full glass-panel flex items-center justify-center bg-tertiary/20 text-tertiary"
    : n === step ? "w-10 h-10 rounded-full flex items-center justify-center bg-tertiary text-on-tertiary"
    : "w-10 h-10 rounded-full glass-panel flex items-center justify-center";

  return (
    <div className="bg-background text-on-surface min-h-screen flex flex-col">
      {/* Header */}
      <header className="fixed top-0 left-0 right-0 z-50 bg-surface/70 backdrop-blur-xl border-b border-on-surface/10 h-20 flex items-center px-5 md:px-16">
        <div className="max-w-[1440px] mx-auto w-full flex justify-between items-center">
          <Link href="/" className="flex items-center gap-3">
            <Image src={LOGO} alt="Logo" width={36} height={36} className="object-contain" unoptimized />
            <span className="font-display-lg text-[24px] text-primary tracking-tighter">POSHAAQ.AI</span>
          </Link>
          <div className="flex items-center gap-4">
            {step < 5 && <span className="font-label-caps text-on-surface-variant hidden md:block">STEP {step} OF 4</span>}
            <button onClick={() => router.push("/")} className="material-symbols-outlined text-primary p-2 hover:bg-surface-variant/50 rounded-full">close</button>
          </div>
        </div>
      </header>

      <main className="flex-grow flex items-center justify-center pt-32 pb-20 px-5 md:px-16">
        <div className="w-full max-w-3xl">
          {/* Progress */}
          {step < 5 && (
            <div className="mb-12 flex justify-between items-center gap-4 relative">
              <div className="absolute top-1/2 left-0 w-full h-[1px] bg-outline-variant -z-10" />
              <div className="absolute top-1/2 left-0 h-[1px] bg-tertiary transition-all duration-700 -z-10" style={{ width: `${progress}%` }} />
              {STEPS.map((label, i) => {
                const n = i + 1;
                const icons = ["photo_camera","straighten","style","cloud"];
                return (
                  <div key={label} className="flex flex-col items-center gap-2">
                    <div className={nodeClass(n)}>
                      <span className="material-symbols-outlined text-[18px]">
                        {n < step ? "check" : icons[i]}
                      </span>
                    </div>
                    <span className={`font-label-caps text-[10px] ${n <= step ? "text-tertiary" : "text-on-surface-variant"}`}>{label}</span>
                  </div>
                );
              })}
            </div>
          )}

          {/* Step 1: Upload */}
          {step === 1 && (
            <div className="glass-panel p-10 rounded-xl space-y-8">
              <div className="text-center">
                <h2 className="font-headline-md text-primary mb-2">Initialize Your Digital Twin</h2>
                <p className="font-body-lg text-on-surface-variant">Upload a clear, full-body photo to begin the AI body mapping process.</p>
              </div>
              <div
                {...getPhotoRootProps()}
                className={`border-2 border-dashed rounded-xl p-12 flex flex-col items-center justify-center transition-colors cursor-pointer group h-80 relative overflow-hidden ${
                  isDragActive ? "border-secondary bg-secondary/5" : "border-outline-variant hover:border-secondary bg-surface-container-low/30"
                }`}
              >
                <input {...getPhotoInputProps()} />
                {photoPreview ? (
                  <>
                    <Image src={photoPreview} alt="Your photo" fill className="object-cover" />
                    {photoConsented && (
                      <div className="absolute top-3 right-3 w-8 h-8 bg-tertiary rounded-full flex items-center justify-center z-10">
                        <span className="material-symbols-outlined text-on-tertiary text-[18px]">check</span>
                      </div>
                    )}
                  </>
                ) : (
                  <div className="text-center z-10">
                    <span className="material-symbols-outlined text-[64px] text-secondary mb-4 opacity-70 group-hover:scale-110 transition-transform">add_a_photo</span>
                    <p className="font-label-caps text-on-surface">DRAG OR CLICK TO UPLOAD</p>
                    <p className="text-[12px] text-on-surface-variant mt-2 italic">Ensure good lighting and minimal clothing for accuracy</p>
                  </div>
                )}
              </div>
              <div className="flex justify-between items-center">
                <button onClick={() => setStep(2)} className="text-on-surface-variant font-label-caps hover:text-primary transition-colors text-sm">
                  Skip for now
                </button>
                <button
                  onClick={() => setStep(2)}
                  disabled={photoFile !== null && !photoConsented}
                  className="btn-primary disabled:opacity-40 disabled:cursor-not-allowed"
                >
                  NEXT PHASE
                </button>
              </div>
            </div>
          )}

          <ConsentModal
            open={showConsent}
            photoPreviewUrl={photoPreview || undefined}
            onAccept={handleConsentAccept}
            onCancel={handleConsentCancel}
          />

          {/* Step 2: Measurements */}
          {step === 2 && (
            <div className="glass-panel p-10 rounded-xl space-y-10">
              <div className="text-center">
                <h2 className="font-headline-md text-primary mb-2">Precision Metrics</h2>
                <p className="font-body-lg text-on-surface-variant">Fine-tune the measurements for a flawless virtual fit.</p>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-10">
                <div className="space-y-6">
                  <div className="space-y-4">
                    <div className="flex justify-between items-center">
                      <label className="font-label-caps text-on-surface">HEIGHT (CM)</label>
                      <span className="text-tertiary font-bold">{height}</span>
                    </div>
                    <input type="range" min={140} max={210} value={height} onChange={(e)=>setHeight(+e.target.value)} className="w-full" />
                  </div>
                  <div className="space-y-4">
                    <div className="flex justify-between items-center">
                      <label className="font-label-caps text-on-surface">WEIGHT (KG)</label>
                      <span className="text-tertiary font-bold">{weight}</span>
                    </div>
                    <input type="range" min={40} max={150} value={weight} onChange={(e)=>setWeight(+e.target.value)} className="w-full" />
                  </div>
                </div>
                <div className="glass-panel bg-surface-container-highest/20 rounded-xl p-6 flex flex-col items-center justify-center border-none">
                  <div className="w-32 h-48 border border-tertiary/30 relative flex items-center justify-center">
                    <div className="absolute inset-0 bg-tertiary/10 animate-pulse" />
                    <span className="material-symbols-outlined text-[48px] text-tertiary">accessibility_new</span>
                  </div>
                  <p className="mt-4 font-label-caps text-[10px] text-on-surface-variant">DYNAMIC AVATAR PREVIEW</p>
                </div>
              </div>
              <div className="flex justify-between">
                <button onClick={() => setStep(1)} className="text-on-surface-variant font-label-caps hover:text-primary transition-colors">BACK</button>
                <button onClick={() => setStep(3)} className="btn-primary">NEXT PHASE</button>
              </div>
            </div>
          )}

          {/* Step 3: Style */}
          {step === 3 && (
            <div className="glass-panel p-10 rounded-xl space-y-10">
              <div className="text-center">
                <h2 className="font-headline-md text-primary mb-2">Identity &amp; Aesthetic</h2>
                <p className="font-body-lg text-on-surface-variant">Curation begins with your unique style persona.</p>
              </div>
              <div className="space-y-8">
                <div className="space-y-4">
                  <label className="font-label-caps text-on-surface">GENDER REPRESENTATION</label>
                  <div className="grid grid-cols-3 gap-4">
                    {[["female","Female"],["male","Male"],["transgender","Neutral"]].map(([val,label])=>(
                      <button key={val} onClick={()=>setGender(val)}
                        className={`p-4 glass-panel rounded-xl font-label-caps text-[12px] flex flex-col items-center gap-2 transition-all ${gender===val ? "border-secondary bg-secondary/10 text-secondary" : "border-outline hover:border-secondary"}`}>
                        <span className="material-symbols-outlined">{val}</span>{label}
                      </button>
                    ))}
                  </div>
                </div>
                <div className="space-y-4">
                  <label className="font-label-caps text-on-surface">PREFERRED AESTHETIC</label>
                  <div className="flex flex-wrap gap-3">
                    {AESTHETICS.map((a)=>(
                      <button key={a} onClick={()=>setAesthetic(a)}
                        className={`px-6 py-2 rounded-full font-label-caps text-[10px] transition-colors ${aesthetic===a ? "border border-secondary bg-secondary/10 text-secondary" : "border border-outline hover:border-secondary"}`}>
                        {a}
                      </button>
                    ))}
                  </div>
                </div>
              </div>
              <div className="flex justify-between">
                <button onClick={() => setStep(2)} className="text-on-surface-variant font-label-caps hover:text-primary transition-colors">BACK</button>
                <button onClick={() => setStep(4)} className="btn-primary">NEXT PHASE</button>
              </div>
            </div>
          )}

          {/* Step 4: Location */}
          {step === 4 && (
            <div className="glass-panel p-10 rounded-xl space-y-10">
              <div className="text-center">
                <h2 className="font-headline-md text-primary mb-2">Environmental Context</h2>
                <p className="font-body-lg text-on-surface-variant">We factor in your local climate for real-time fabric suggestions.</p>
              </div>
              <div className="space-y-8 max-w-md mx-auto">
                <div className="relative">
                  <span className="material-symbols-outlined absolute left-4 top-1/2 -translate-y-1/2 text-outline">location_on</span>
                  <input
                    value={city} onChange={(e)=>setCity(e.target.value)}
                    className="w-full bg-surface-container-low border border-outline-variant rounded-xl py-5 pl-12 pr-6 font-label-caps focus:border-secondary focus:ring-1 focus:ring-secondary outline-none transition-all"
                    placeholder="ENTER YOUR CITY"
                  />
                </div>
                <div className="glass-panel bg-surface-container-high/40 p-6 rounded-xl flex items-center gap-6">
                  <div className="w-16 h-16 rounded-full bg-tertiary/10 flex items-center justify-center">
                    <span className="material-symbols-outlined text-tertiary text-[32px]">wb_sunny</span>
                  </div>
                  <div>
                    <p className="font-label-caps text-on-surface-variant text-[10px]">SMART SUGGESTION</p>
                    <p className="font-body-md text-on-surface italic">"Light linen and breathable knits recommended for your region."</p>
                  </div>
                </div>
              </div>
              <div className="flex justify-between">
                <button onClick={() => setStep(3)} className="text-on-surface-variant font-label-caps hover:text-primary transition-colors">BACK</button>
                <button onClick={finalize} className="btn-primary">GENERATE AVATAR</button>
              </div>
            </div>
          )}

          {/* Step 5: Loading */}
          {step === 5 && (
            <div className="text-center space-y-10">
              <div className="flex flex-col items-center justify-center">
                <div className="relative w-48 h-48 mb-8">
                  <div className="absolute inset-0 rounded-full border-4 border-secondary/20" />
                  <div className="absolute inset-0 rounded-full border-4 border-secondary border-t-transparent animate-spin" />
                  <div className="absolute inset-0 flex items-center justify-center">
                    <span className="material-symbols-outlined text-[64px] text-secondary">
                      {["memory","accessibility_new","check_circle"][loadingPhase]}
                    </span>
                  </div>
                </div>
                <h2 className="font-headline-md text-primary mb-4">
                  {["ANALYZING BODY DATA","BUILDING AVATAR","READY"][loadingPhase]}
                </h2>
                <div className="w-64 h-1 bg-surface-container rounded-full overflow-hidden">
                  <div className="h-full bg-tertiary transition-all duration-[3000ms]" style={{ width: `${(loadingPhase + 1) * 33}%` }} />
                </div>
                <p className="font-label-caps text-on-surface-variant mt-4 text-[12px] tracking-[0.2em]">
                  {["EXTRACTING DIMENSIONS...","GENERATING NEURAL MESH...","YOUR DIGITAL CLOSET IS OPEN"][loadingPhase]}
                </p>
              </div>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
