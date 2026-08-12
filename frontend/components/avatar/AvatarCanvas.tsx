"use client";
import { useEffect, useRef, useState } from "react";

interface AvatarCanvasProps {
  meshUrl?: string | null;
  skinTone?: string;
  fallbackImageUrl?: string;
  className?: string;
}

/**
 * Real Three.js 3D viewport for the avatar mesh produced by the backend's
 * /avatar/create endpoint (OBJ file in Supabase Storage). Loads the mesh,
 * applies a skin-tone material, mounts OrbitControls for rotate/zoom.
 *
 * Falls back to a static 2D image (the avatar preview PNG) if no mesh URL
 * is available yet, or if mesh loading fails — so the page never shows a
 * broken viewport.
 *
 * This replaces the static <Image> placeholder previously used on
 * app/avatar/page.tsx.
 */
export default function AvatarCanvas({
  meshUrl,
  skinTone = "#C68642",
  fallbackImageUrl,
  className = "",
}: AvatarCanvasProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const [loadFailed, setLoadFailed] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!meshUrl || !containerRef.current) {
      setLoading(false);
      return;
    }

    let renderer: any;
    let animationId: number;
    let disposed = false;

    (async () => {
      try {
        const THREE = await import("three");
        const { OBJLoader } = await import("three/examples/jsm/loaders/OBJLoader.js");
        const { OrbitControls } = await import("three/examples/jsm/controls/OrbitControls.js");

        if (disposed || !containerRef.current) return;

        const container = containerRef.current;
        const width  = container.clientWidth;
        const height = container.clientHeight;

        // ── Scene setup ──────────────────────────────────────────────
        const scene = new THREE.Scene();
        scene.background = null; // transparent — let CSS glass-panel bg show through

        const camera = new THREE.PerspectiveCamera(35, width / height, 0.1, 100);
        camera.position.set(0, 1.4, 3.2);

        renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
        renderer.setSize(width, height);
        renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
        container.innerHTML = "";
        container.appendChild(renderer.domElement);

        // ── Lighting ─────────────────────────────────────────────────
        const keyLight = new THREE.DirectionalLight(0xffffff, 1.2);
        keyLight.position.set(2, 4, 3);
        scene.add(keyLight);

        const fillLight = new THREE.DirectionalLight(0xcabeff, 0.4); // secondary lavender rim
        fillLight.position.set(-2, 1, -2);
        scene.add(fillLight);

        scene.add(new THREE.AmbientLight(0xffffff, 0.5));

        // ── Controls ─────────────────────────────────────────────────
        const controls = new OrbitControls(camera, renderer.domElement);
        controls.enableDamping = true;
        controls.dampingFactor = 0.08;
        controls.minDistance = 1.5;
        controls.maxDistance = 6;
        controls.target.set(0, 1, 0);
        controls.autoRotate = true;
        controls.autoRotateSpeed = 1.2;

        // ── Load mesh ────────────────────────────────────────────────
        const loader = new OBJLoader();
        const material = new THREE.MeshStandardMaterial({
          color: skinTone,
          roughness: 0.6,
          metalness: 0.05,
        });

        loader.load(
          meshUrl,
          (object: any) => {
            object.traverse((child: any) => {
              if (child.isMesh) child.material = material;
            });

            // center + scale to fit viewport
            const box = new THREE.Box3().setFromObject(object);
            const size = box.getSize(new THREE.Vector3());
            const center = box.getCenter(new THREE.Vector3());
            object.position.sub(center);

            const maxDim = Math.max(size.x, size.y, size.z);
            const scale = 2 / (maxDim || 1);
            object.scale.setScalar(scale);

            scene.add(object);
            setLoading(false);
          },
          undefined,
          (err: any) => {
            console.error("OBJ load failed:", err);
            setLoadFailed(true);
            setLoading(false);
          },
        );

        // ── Render loop ──────────────────────────────────────────────
        const animate = () => {
          if (disposed) return;
          controls.update();
          renderer.render(scene, camera);
          animationId = requestAnimationFrame(animate);
        };
        animate();

        // ── Resize handling ──────────────────────────────────────────
        const handleResize = () => {
          if (!container) return;
          const w = container.clientWidth;
          const h = container.clientHeight;
          camera.aspect = w / h;
          camera.updateProjectionMatrix();
          renderer.setSize(w, h);
        };
        window.addEventListener("resize", handleResize);

        return () => {
          window.removeEventListener("resize", handleResize);
        };
      } catch (err) {
        console.error("Three.js setup failed:", err);
        setLoadFailed(true);
        setLoading(false);
      }
    })();

    return () => {
      disposed = true;
      if (animationId) cancelAnimationFrame(animationId);
      if (renderer) {
        renderer.dispose();
      }
    };
  }, [meshUrl, skinTone]);

  // ── Fallback: no mesh URL, or load failed ───────────────────────────
  if (!meshUrl || loadFailed) {
    return (
      <div className={`relative flex items-center justify-center ${className}`}>
        {fallbackImageUrl ? (
          // eslint-disable-next-line @next/next/no-img-element
          <img src={fallbackImageUrl} alt="Avatar preview" className="h-full w-auto object-contain drop-shadow-[0_0_50px_rgba(202,190,255,0.2)]" />
        ) : (
          <div className="flex flex-col items-center gap-3 text-on-surface-variant">
            <span className="material-symbols-outlined text-[80px] opacity-30">accessibility_new</span>
            <p className="font-label-caps text-xs">
              {loadFailed ? "3D model unavailable — showing preview" : "No avatar yet"}
            </p>
          </div>
        )}
      </div>
    );
  }

  return (
    <div className={`relative ${className}`}>
      <div ref={containerRef} className="w-full h-full" />
      {loading && (
        <div className="absolute inset-0 flex items-center justify-center bg-background/40">
          <div className="w-10 h-10 border-3 border-secondary border-t-transparent rounded-full animate-spin" />
        </div>
      )}
    </div>
  );
}
