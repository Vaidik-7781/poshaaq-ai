import type { MetadataRoute } from "next";

const BASE_URL = process.env.NEXT_PUBLIC_SITE_URL || "https://poshaaq.ai";

export default function sitemap(): MetadataRoute.Sitemap {
  const routes = [
    "", "catalog", "ethnic", "stylist", "community", "stores",
    "auth/login", "auth/signup", "privacy", "terms",
  ];

  return routes.map((route) => ({
    url: `${BASE_URL}/${route}`,
    lastModified: new Date(),
    changeFrequency: route === "" ? "daily" : "weekly",
    priority: route === "" ? 1 : 0.7,
  }));
}
