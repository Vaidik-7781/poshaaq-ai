export default function TryOnLoading() {
  return (
    <div className="bg-background text-on-surface h-screen flex overflow-hidden">
      {/* Sidebar skeleton */}
      <div className="w-72 h-full border-r border-outline-variant/20 p-6 glass-panel">
        <div className="h-8 w-40 bg-surface-container-high rounded animate-pulse mb-10" />
        <div className="space-y-3">
          {[...Array(7)].map((_, i) => (
            <div key={i} className="h-12 bg-surface-container-high rounded-xl animate-pulse" />
          ))}
        </div>
      </div>

      {/* Catalog skeleton */}
      <div className="w-[480px] h-full border-r border-outline-variant/20 bg-surface-container-lowest p-6">
        <div className="h-8 w-32 bg-surface-container-high rounded animate-pulse mb-6" />
        <div className="grid grid-cols-2 gap-4">
          {[...Array(6)].map((_, i) => (
            <div key={i} className="aspect-[3/4] bg-surface-container-high rounded-2xl animate-pulse" />
          ))}
        </div>
      </div>

      {/* Viewport skeleton */}
      <div className="flex-1 flex items-center justify-center">
        <div className="w-16 h-16 border-4 border-secondary border-t-transparent rounded-full animate-spin" />
      </div>
    </div>
  );
}
