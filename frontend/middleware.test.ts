/**
 * middleware.test.ts
 *
 * Verifies the Clerk auth middleware actually protects routes correctly
 * against a REAL Clerk instance — not just that the code compiles.
 *
 * This is a manual/integration-style test (Next.js middleware can't be
 * easily unit-tested with jsdom since it runs in the Edge runtime).
 * Run these checks manually after any middleware.ts change, ideally
 * scripted via Playwright/Cypress in a full E2E suite later.
 *
 * Run with: npx tsx middleware.test.ts
 * (requires NEXT_PUBLIC_BACKEND_URL pointed at a running dev server)
 */

const BASE_URL = process.env.TEST_FRONTEND_URL || "http://localhost:3000";

interface RouteCheck {
  path: string;
  expectedBehavior: "public" | "redirect_to_login";
}

const ROUTES_TO_CHECK: RouteCheck[] = [
  // public routes — should load without auth
  { path: "/",               expectedBehavior: "public" },
  { path: "/catalog",        expectedBehavior: "public" },
  { path: "/ethnic",         expectedBehavior: "public" },
  { path: "/stores",         expectedBehavior: "public" },
  { path: "/community",      expectedBehavior: "public" },
  { path: "/stylist",        expectedBehavior: "public" },
  { path: "/auth/login",     expectedBehavior: "public" },
  { path: "/auth/signup",    expectedBehavior: "public" },
  { path: "/privacy",        expectedBehavior: "public" },
  { path: "/terms",          expectedBehavior: "public" },

  // protected routes — should redirect unauthenticated users to login
  { path: "/tryon",          expectedBehavior: "redirect_to_login" },
  { path: "/wardrobe",       expectedBehavior: "redirect_to_login" },
  { path: "/outfits",        expectedBehavior: "redirect_to_login" },
  { path: "/profile",        expectedBehavior: "redirect_to_login" },
  { path: "/avatar",         expectedBehavior: "redirect_to_login" },
  { path: "/onboarding",     expectedBehavior: "redirect_to_login" },
];

async function checkRoute(route: RouteCheck): Promise<{ path: string; pass: boolean; detail: string }> {
  try {
    const res = await fetch(`${BASE_URL}${route.path}`, {
      redirect: "manual", // don't auto-follow, we want to inspect the redirect itself
    });

    const isRedirect = res.status >= 300 && res.status < 400;
    const location = res.headers.get("location") || "";
    const redirectsToAuth = location.includes("/auth/login") || location.includes("sign-in") || location.includes("clerk");

    if (route.expectedBehavior === "public") {
      const pass = res.status === 200 || res.status === 304;
      return {
        path: route.path,
        pass,
        detail: pass ? "OK — loaded without redirect" : `FAIL — got status ${res.status}, expected 200`,
      };
    } else {
      // protected route, no auth cookie sent — middleware should redirect
      const pass = isRedirect && redirectsToAuth;
      return {
        path: route.path,
        pass,
        detail: pass
          ? `OK — redirected to ${location}`
          : `FAIL — expected redirect to login, got status ${res.status}${location ? `, location=${location}` : ""}`,
      };
    }
  } catch (err: any) {
    return { path: route.path, pass: false, detail: `ERROR — ${err.message}` };
  }
}

async function runChecks() {
  console.log(`\nChecking middleware route protection against ${BASE_URL}\n`);
  console.log("NOTE: This sends unauthenticated requests only. It confirms");
  console.log("public routes load and protected routes redirect. It does NOT");
  console.log("test that an authenticated user can actually reach protected");
  console.log("routes — verify that manually by logging in via the browser.\n");

  let passCount = 0;
  let failCount = 0;

  for (const route of ROUTES_TO_CHECK) {
    const result = await checkRoute(route);
    const icon = result.pass ? "✓" : "✗";
    console.log(`  ${icon} ${result.path.padEnd(20)} ${result.detail}`);
    if (result.pass) passCount++;
    else failCount++;
  }

  console.log(`\n${passCount}/${ROUTES_TO_CHECK.length} checks passed`);

  if (failCount > 0) {
    console.log("\n⚠ Some routes did not behave as expected. Check middleware.ts");
    console.log("  publicRoutes array and confirm CLERK_SECRET_KEY is set correctly.");
    process.exit(1);
  } else {
    console.log("\n✓ All route protection checks passed.");
    console.log("\nManual follow-up still required:");
    console.log("  1. Log in via browser, confirm /tryon loads with full UI");
    console.log("  2. Confirm UserButton shows correct profile info");
    console.log("  3. Confirm sign-out redirects correctly and re-protects routes");
  }
}

runChecks();
