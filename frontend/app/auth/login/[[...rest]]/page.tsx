import { SignIn } from "@clerk/nextjs";
import Image from "next/image";
import Link from "next/link";

export default function LoginPage() {
  return (
    <main className="flex min-h-screen flex-col md:flex-row overflow-hidden">
      {/* Left: editorial image */}
      <section className="relative hidden md:flex md:w-1/2 lg:w-3/5 h-screen overflow-hidden">
        <div className="absolute inset-0">
          <Image
            src="https://lh3.googleusercontent.com/aida-public/AB6AXuCpEOlyA9ImnC4ZU2M1-w_wt-6mvJ72sZ0UYPCfPhjHAC84jOCoLtYvYNr_lk2yYMa0Il_xd1EM66LqlyH41WA2ypLoBG8wjV6hIi2Kw60-S5TUEG1iRgZ4vduPkTyndg3J9pHIaYVUOau5wGViXsqOgDSvUIvYJqhzGsaoVIq4A4Tga55xmMxW2TDwtu09KvZEKMJqKsH0W1tm7nraXzRt9bagx92YS4HrMKTpd0IIWpT2bxkz4b4a12QtACOiZVt5lzhXO6Tt_ZCH"
            alt="POSHAAQ.AI Fashion"
            fill
            className="object-cover"
          />
        </div>
        <div className="absolute inset-0 bg-gradient-to-r from-background/40 to-transparent z-10 flex flex-col justify-between p-16">
          <Link href="/" className="flex items-center gap-3">
            <Image
              src="https://drive.google.com/uc?export=view&id=1Dm-a9-q71JXS2yxoDOAkVDXydEMsNJeH"
              alt="Logo"
              width={44}
              height={44}
              className="object-contain"
              unoptimized
            />
            <span className="font-display-lg text-[40px] tracking-tight text-primary select-none">POSHAAQ.AI</span>
          </Link>
          <div className="max-w-md">
            <p className="font-label-caps text-label-caps text-secondary mb-4">COLLECTION v2.0</p>
            <h2 className="font-headline-md text-headline-md text-on-surface mb-2">Redefining the digital silhouette.</h2>
            <p className="text-on-surface-variant font-body-lg">Experience the next evolution of personal styling through generative fashion intelligence.</p>
          </div>
        </div>
        <div className="absolute -bottom-24 -left-24 w-96 h-96 bg-secondary/10 rounded-full blur-[100px] pointer-events-none" />
      </section>

      {/* Right: Clerk SignIn */}
      <section className="flex flex-col flex-1 justify-center items-center px-8 md:px-16 py-12 relative bg-background">
        <div className="md:hidden absolute top-8 left-8">
          <Link href="/" className="flex items-center gap-2">
            <Image src="https://drive.google.com/uc?export=view&id=1Dm-a9-q71JXS2yxoDOAkVDXydEMsNJeH" alt="Logo" width={36} height={36} className="object-contain" unoptimized />
            <span className="font-display-lg text-[28px] text-primary tracking-tight">POSHAAQ.AI</span>
          </Link>
        </div>
        <div className="w-full max-w-[440px]">
          <div className="text-center md:text-left mb-10">
            <h2 className="font-headline-md text-headline-md text-on-surface mb-2">Welcome back</h2>
            <p className="text-on-surface-variant font-body-lg">The future of haute couture awaits your command.</p>
          </div>
          <div className="glass-panel p-2 rounded-xl ai-glow">
            <SignIn
              afterSignInUrl="/tryon"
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
                  socialButtonsBlockButtonText: "font-body-md",
                },
              }}
            />
          </div>
          <div className="mt-8 text-center">
            <div className="flex justify-center gap-6">
              <Link href="#" className="font-label-caps text-label-caps text-outline hover:text-secondary transition-colors">Privacy Policy</Link>
              <Link href="#" className="font-label-caps text-label-caps text-outline hover:text-secondary transition-colors">AI Ethics</Link>
            </div>
          </div>
        </div>
        <div className="absolute bottom-0 right-0 w-64 h-64 bg-secondary/5 rounded-full blur-[80px] pointer-events-none" />
      </section>
    </main>
  );
}
