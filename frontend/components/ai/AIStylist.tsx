"use client";
import { useState } from "react";
import { useUser } from "@clerk/nextjs";
import Image from "next/image";
import { suggestOutfit } from "@/lib/api";
import { usePoshaaqStore } from "@/store/poshaaqStore";
import type { OutfitSuggestion, Product } from "@/types";
import toast from "react-hot-toast";

const OCCASION_CARDS = [
  { id: "college",    label: "College Look", sub: "Casual" },
  { id: "date_night", label: "Date Night",   sub: "Smart Casual" },
  { id: "wedding",    label: "Wedding",      sub: "Ethnic" },
  { id: "gym",        label: "Gym Ready",    sub: "Athletic" },
];

interface AIStylistProps {
  gender?: string;
  city?: string;
  className?: string;
}

/**
 * Real AI Stylist panel — clicking an occasion card actually calls
 * POST /stylist/suggest and auto-populates the outfit cart with the
 * returned product IDs. Previously these cards were decorative only.
 */
export default function AIStylist({ gender = "male", city, className = "" }: AIStylistProps) {
  const { user } = useUser();
  const store = usePoshaaqStore();
  const [loadingOccasion, setLoadingOccasion] = useState<string | null>(null);
  const [tip, setTip] = useState<string | null>(null);

  const handleOccasionClick = async (occasionId: string) => {
    setLoadingOccasion(occasionId);
    setTip(null);

    try {
      const res = await suggestOutfit({
        occasion: occasionId,
        gender,
        city,
        measurements: store.userMeasurements || undefined,
      });

      const { suggestion, products } = res;

      // clear current selection and add the AI-suggested items
      store.clearItems();
      const ids: (string | null)[] = [
        suggestion.top_id, suggestion.bottom_id, suggestion.shoes_id, suggestion.accessory_id,
      ];
      let addedCount = 0;
      for (const id of ids) {
        if (id && products[id]) {
          store.addItem(products[id] as Product);
          addedCount++;
        }
      }

      if (addedCount === 0) {
        toast.error("No matching products found for this occasion yet");
        return;
      }

      setTip(suggestion.occasion_tip);
      toast.success(`${addedCount} items added — ${suggestion.color_story}`);
    } catch (err: any) {
      toast.error(err?.response?.data?.detail || "Couldn't generate a suggestion. Try again.");
    } finally {
      setLoadingOccasion(null);
    }
  };

  return (
    <div className={className}>
      <div className="flex items-center gap-3 mb-4">
        <div className="w-10 h-10 rounded-full bg-secondary/20 flex items-center justify-center">
          <span className="material-symbols-outlined text-secondary">smart_toy</span>
        </div>
        <div>
          <h3 className="font-body-md font-bold">Stylist AI</h3>
          <p className="font-label-caps text-[10px] text-on-surface-variant">Powered by Couture Engine</p>
        </div>
      </div>

      <div className="flex gap-3 overflow-x-auto pb-2 no-scrollbar">
        {OCCASION_CARDS.map((occ) => {
          const isLoading = loadingOccasion === occ.id;
          return (
            <button
              key={occ.id}
              onClick={() => handleOccasionClick(occ.id)}
              disabled={loadingOccasion !== null}
              className="flex-shrink-0 w-28 aspect-video rounded-xl relative overflow-hidden group cursor-pointer border border-outline-variant/20 disabled:opacity-60 transition-opacity"
            >
              <div className="absolute inset-0 bg-surface-container-high" />
              <div className="absolute inset-0 flex items-center justify-center p-2 text-center">
                {isLoading ? (
                  <div className="w-5 h-5 border-2 border-secondary border-t-transparent rounded-full animate-spin" />
                ) : (
                  <div>
                    <p className="font-label-caps text-[9px] text-secondary">{occ.sub}</p>
                    <p className="font-label-caps text-[10px] text-on-surface">{occ.label}</p>
                  </div>
                )}
              </div>
            </button>
          );
        })}
      </div>

      {tip && (
        <div className="mt-3 p-3 bg-secondary/5 border border-secondary/20 rounded-xl">
          <p className="text-xs text-on-surface-variant italic">"{tip}"</p>
        </div>
      )}
    </div>
  );
}
