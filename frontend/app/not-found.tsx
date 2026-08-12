import Link from "next/link";

export default function NotFound() {
  return (
    <div className="min-h-screen bg-background text-on-surface flex items-center justify-center px-6">
      <div className="max-w-md w-full text-center">
        <p className="font-label-caps text-label-caps text-secondary mb-4">ERROR 404</p>
        <h1 className="font-display-lg text-[56px] text-primary mb-4">Page Not Found</h1>
        <p className="font-body-md text-on-surface-variant mb-10">
          This look doesn't exist in our digital catalog. Let's get you back to your wardrobe.
        </p>
        <Link href="/">
          <button className="btn-primary">Back to Home</button>
        </Link>
      </div>
    </div>
  );
}
