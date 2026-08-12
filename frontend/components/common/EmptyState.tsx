import Link from "next/link";

interface EmptyStateProps {
  icon?: string;
  title: string;
  message?: string;
  actionLabel?: string;
  actionHref?: string;
  onAction?: () => void;
}

/**
 * Reusable empty-state UI — no products found, no saved outfits,
 * empty wardrobe, empty community feed, etc.
 */
export default function EmptyState({
  icon = "inventory_2",
  title,
  message,
  actionLabel,
  actionHref,
  onAction,
}: EmptyStateProps) {
  return (
    <div className="flex flex-col items-center justify-center py-20 px-6 text-center">
      <div className="w-20 h-20 rounded-full bg-surface-container-high flex items-center justify-center mb-6 border border-outline-variant/30">
        <span className="material-symbols-outlined text-[40px] text-on-surface-variant">{icon}</span>
      </div>
      <h3 className="font-headline-md text-xl text-on-surface mb-2">{title}</h3>
      {message && (
        <p className="font-body-md text-on-surface-variant text-sm max-w-md mb-8">{message}</p>
      )}
      {actionLabel && actionHref && (
        <Link href={actionHref}>
          <button className="btn-primary">{actionLabel}</button>
        </Link>
      )}
      {actionLabel && onAction && !actionHref && (
        <button onClick={onAction} className="btn-primary">{actionLabel}</button>
      )}
    </div>
  );
}
