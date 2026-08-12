# POSHAAQ.AI — Frontend

Next.js 14 frontend for the virtual fashion try-on platform.

## Pages built

| Route | Description |
|---|---|
| `/` | Landing page |
| `/auth/login` | Clerk sign-in |
| `/auth/signup` | Clerk sign-up |
| `/onboarding` | 4-step body scan + measurements + style setup |
| `/tryon` | Main try-on workspace (catalog + viewport + AI stylist) |
| `/avatar` | 3D avatar management + brand size chart |
| `/wardrobe` | Personal wardrobe upload + management |
| `/outfits` | Saved outfits + community feed |
| `/catalog` | Full product catalog with filters |
| `/stylist` | AI Stylist — occasion cards, weather, body advice |
| `/community` | Public trend feed + leaderboard |
| `/profile` | User profile, measurements, style DNA |
| `/stores` | Partner store directory (Myntra/AJIO/Amazon/Flipkart/Meesho) |
| `/ethnic` | Ethnic wear showcase — saree draping, lehenga, sherwani |

## Setup

```bash
npm install
cp .env.example .env.local
# Fill in NEXT_PUBLIC_BACKEND_URL and Clerk keys
npm run dev
```

Visit `http://localhost:3000`.

## Logo

The POSHAAQ.AI logo is referenced via the Google Drive share link converted to a direct-view URL:

```
https://drive.google.com/uc?export=view&id=1Dm-a9-q71JXS2yxoDOAkVDXydEMsNJeH
```

Used in `Navbar.tsx`, `AppSidebar.tsx`, `Footer.tsx`, auth pages, and onboarding header.

**Note:** Google Drive direct-view links can be rate-limited or blocked for hotlinking in production. For production, download the logo and place it at `public/logo.png`, then replace the `LOGO_URL` constant in each component with `"/logo.png"`.

## Connecting to backend

All API calls go through `lib/api.ts`, which targets `NEXT_PUBLIC_BACKEND_URL` (the FastAPI backend). Update this env var to your deployed backend URL (HuggingFace Space, Railway, etc).

## State management

Global state lives in `store/poshaaqStore.ts` (Zustand): selected try-on items, avatar data, generated results, UI state. No prop drilling needed — any component can `usePoshaaqStore()`.

## Design system

All design tokens (colors, fonts, spacing) match the original HTML mockups exactly, ported into `tailwind.config.ts` and `app/globals.css`. Glass panels, AI glow effects, and the secondary/tertiary lavender-mint palette are shared utility classes (`.glass-panel`, `.ai-glow`, `.btn-primary`, etc.) so every page stays visually consistent.

## Still to wire up for full production

- Replace placeholder Google image URLs with your seeded Supabase product images
- Hook `PhotoUpload` flow in onboarding to actually call `/avatar/create`
- Wire `/wardrobe` upload dropzone to `POST /wardrobe/upload` (multipart)
- Wire `/stylist` occasion cards to `POST /stylist/suggest`
- Wire `/community` like buttons to `POST /outfits/{id}/like`
- Add Three.js `<AvatarCanvas />` for true 3D rotation on `/avatar` (currently 2D image placeholder)
