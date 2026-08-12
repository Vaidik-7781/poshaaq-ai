export default function CatalogLoading() {
  return (
    <div className="bg-background min-h-screen pt-32 px-5 md:px-16 max-w-[1440px] mx-auto">
      <div className="h-10 w-80 bg-surface-container-high rounded animate-pulse mb-8" />
      <div className="flex gap-3 mb-8">
        {[...Array(5)].map((_, i) => (
          <div key={i} className="h-9 w-24 bg-surface-container-high rounded-full animate-pulse" />
        ))}
      </div>
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
        {[...Array(6)].map((_, i) => (
          <div key={i} className="rounded-xl overflow-hidden">
            <div className="aspect-[4/5] bg-surface-container-high animate-pulse" />
            <div className="p-4 space-y-2 mt-2">
              <div className="h-4 bg-surface-container-high rounded w-3/4 animate-pulse" />
              <div className="h-4 bg-surface-container-high rounded w-1/2 animate-pulse" />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
