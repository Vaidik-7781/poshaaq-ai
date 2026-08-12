import { SignUp } from "@clerk/nextjs";
import Image from "next/image";
import Link from "next/link";

export default function SignupPage() {
  return (
    <main className="flex min-h-screen flex-col md:flex-row overflow-hidden">
      <section className="w-full md:w-1/2 flex items-center justify-center p-8 md:p-16 bg-background z-10">
        <div className="max-w-[440px] w-full flex flex-col items-center">
          <header className="mb-10 text-center">
            <Link href="/" className="flex items-center justify-center gap-3 mb-4">
              <Image src="https://drive.google.com/uc?export=view&id=1Dm-a9-q71JXS2yxoDOAkVDXydEMsNJeH" alt="Logo" width={48} height={48} className="object-contain" unoptimized />
              <span className="font-display-lg text-[40px] text-primary tracking-tight">POSHAAQ.AI</span>
            </Link>
            <p className="font-body-lg text-on-surface-variant italic">Begin your digital twin journey.</p>
          </header>
          <div className="glass-panel p-2 rounded-xl ai-glow w-full">
            <SignUp
              afterSignUpUrl="/onboarding"
              appearance={{
                elements: {
                  rootBox: "w-full",
                  card: "bg-transparent shadow-none border-none w-full",
                  headerTitle: "text-on-surface font-headline-md",
                  headerSubtitle: "text-on-surface-variant",
                  formButtonPrimary: "bg-secondary text-on-secondary hover:brightness-110 font-label-caps tracking-widest rounded-full py-3",
                  formFieldInput: "bg-surface-container-low border-outline-variant text-on-surface rounded-lg focus:border-secondary",
                  formFieldLabel: "text-on-surface-variant font-label-caps text-[11px] uppercase",
                  footerActionLink: "text-secondary hover:text-primary",
                  dividerLine: "bg-outline-variant",
                  dividerText: "text-outline font-label-caps text-[10px]",
                  socialButtonsBlockButton: "border-outline-variant bg-surface-container-high text-on-surface hover:bg-surface-container-highest",
                },
              }}
            />
          </div>
        </div>
      </section>
      <section className="hidden md:block w-1/2 relative h-screen">
        <Image src="https://lh3.googleusercontent.com/aida-public/AB6AXuAlQta1AqqdRmBP1TTcxC_wXzyrbVhR4B063hOfRl7J60kwrDqGwoSF5_WriuTikvOWJukuNbsB1ASd1SBR3AJ96hupYIIXHbBDzbJ7DaPYFMsm_Z2MXo_xNEW3QoEu86PCw4p-Wto6hjwUXSpLZMzHXB91dSsTRpN-EvO5sBongrpuiiQvT5s0wsTNXDuERVRcGrT3hu0Hk2P0CzvvhHwnybfueVMZW7QFcI_R73BslGwYWTuw220-ZX5fD7fuQnpyqFjRCBv3cqUU" alt="Fashion" fill className="object-cover" />
        <div className="absolute inset-0 bg-gradient-to-l from-transparent to-background/40" />
        <div className="absolute bottom-16 right-16 text-right max-w-sm">
          <p className="font-label-caps text-label-caps text-secondary mb-2">PRECISION TAILORING 2.0</p>
          <h2 className="font-headline-md text-headline-md text-primary leading-tight">Your Digital Reflection Awaits.</h2>
        </div>
        <div className="absolute top-0 left-0 w-full h-[2px] bg-gradient-to-r from-transparent via-secondary to-transparent opacity-50" />
      </section>
    </main>
  );
}
