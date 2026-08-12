import type { MetadataRoute } from "next";

export default function robots(): MetadataRoute.Robots {
  return {
    rules: [
      {
        userAgent: "*",
        allow: "/",
        disallow: ["/tryon", "/wardrobe", "/outfits", "/profile", "/avatar", "/onboarding"],
      },
    ],
    sitemap: `${process.env.NEXT_PUBLIC_SITE_URL || "https://poshaaq.ai"}/sitemap.xml`,
  };
}
