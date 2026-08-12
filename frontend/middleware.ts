import { clerkMiddleware, createRouteMatcher } from "@clerk/nextjs/server";

// Routes that do NOT require authentication.
// Everything else is protected by default.
const isPublicRoute = createRouteMatcher([
  "/",
  "/catalog(.*)",
  "/ethnic(.*)",
  "/stores(.*)",
  "/community(.*)",
  "/stylist(.*)",
  "/auth/login(.*)",
  "/auth/signup(.*)",
  "/privacy",
  "/terms",
  "/sitemap.xml",
  "/robots.txt",
]);

export default clerkMiddleware((auth, req) => {
  if (!isPublicRoute(req)) {
    auth().protect();
  }
});

export const config = {
  matcher: [
    // Skip Next.js internals and all static files, unless found in search params
    "/((?!_next|[^?]*\\.(?:html?|css|js(?!on)|jpe?g|webp|png|gif|svg|ttf|woff2?|ico|csv|docx?|xlsx?|zip|webmanifest)).*)",
    // Always run for API routes
    "/(api|trpc)(.*)",
  ],
};
