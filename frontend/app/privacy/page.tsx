import Navbar from "@/components/layout/Navbar";
import Footer from "@/components/layout/Footer";

export default function PrivacyPage() {
  return (
    <div className="bg-background text-on-surface min-h-screen">
      <Navbar />
      <main className="pt-32 pb-20 px-5 md:px-16 max-w-3xl mx-auto">
        <h1 className="font-display-lg text-[40px] text-primary mb-2">Privacy Policy</h1>
        <p className="font-label-caps text-label-caps text-on-surface-variant mb-12">Last updated: June 2026</p>

        <div className="space-y-10 font-body-md text-on-surface-variant leading-relaxed">
          <section>
            <h2 className="font-headline-md text-xl text-on-surface mb-3">1. What we collect</h2>
            <p className="mb-3">
              When you use POSHAAQ.AI's virtual try-on features, we collect: full-body photographs you
              upload, derived body measurements (height, chest, waist, hip, shoulder width), skin tone
              estimates, and the garment combinations you try on. We also collect standard account
              information (name, email) via our authentication provider, Clerk.
            </p>
            <p>
              We do not collect this data unless you explicitly consent before each photo upload. You
              will see a consent prompt the first time you upload a photo, and you may withdraw consent
              at any time from your Profile page.
            </p>
          </section>

          <section>
            <h2 className="font-headline-md text-xl text-on-surface mb-3">2. How we use your photo</h2>
            <p className="mb-3">
              Your uploaded photo is sent to a third-party AI image processing service (currently a
              HuggingFace-hosted IDM-VTON model, and may include Replicate.com as a fallback) solely to
              generate the virtual try-on image showing you wearing selected garments. The photo and any
              generated images are stored in our database (Supabase) to let you view your try-on history
              and saved avatar.
            </p>
            <p>
              We do not use your photo to train any AI model, and we do not sell, rent, or share your
              photo with advertisers or data brokers.
            </p>
          </section>

          <section>
            <h2 className="font-headline-md text-xl text-on-surface mb-3">3. Retention &amp; deletion</h2>
            <p className="mb-3">
              Uploaded photos are retained for up to 90 days unless you save them as your active avatar,
              in which case they are kept until you delete your avatar or account. You can request
              deletion of any specific photo, or all of your data, at any time from your Profile page
              under "Governance &rarr; Terminate Account," or by emailing us directly.
            </p>
            <p>
              When you delete your account, all associated photos, avatar data, try-on history, and
              wardrobe items are permanently removed from our systems within 30 days.
            </p>
          </section>

          <section>
            <h2 className="font-headline-md text-xl text-on-surface mb-3">4. Third parties we share data with</h2>
            <ul className="list-disc pl-6 space-y-2">
              <li><strong className="text-on-surface">Clerk</strong> — authentication and account management</li>
              <li><strong className="text-on-surface">Supabase</strong> — database and file storage (hosted on AWS infrastructure)</li>
              <li><strong className="text-on-surface">HuggingFace / Replicate</strong> — AI image processing for virtual try-on generation</li>
              <li><strong className="text-on-surface">Groq</strong> — AI outfit suggestion text generation (does not receive your photo)</li>
              <li><strong className="text-on-surface">OpenWeatherMap</strong> — weather data for styling suggestions (receives only your city name, not your photo)</li>
            </ul>
          </section>

          <section>
            <h2 className="font-headline-md text-xl text-on-surface mb-3">5. Your rights</h2>
            <p className="mb-3">
              You have the right to access the data we hold about you, request its deletion, and
              withdraw consent for photo processing at any time. You can exercise these rights directly
              through your Profile page, or by contacting us.
            </p>
          </section>

          <section>
            <h2 className="font-headline-md text-xl text-on-surface mb-3">6. Children</h2>
            <p>
              POSHAAQ.AI is not intended for use by anyone under 18. We do not knowingly collect data
              from minors.
            </p>
          </section>

          <section>
            <h2 className="font-headline-md text-xl text-on-surface mb-3">7. Contact</h2>
            <p>
              For privacy questions or data deletion requests, contact us at{" "}
              <a href="mailto:privacy@poshaaq.ai" className="text-secondary hover:underline">privacy@poshaaq.ai</a>.
            </p>
          </section>
        </div>
      </main>
      <Footer />
    </div>
  );
}
