/**
 * TarotCard — A single tarot card with CSS flip animation.
 *
 * Shows a mystical back face, flips to reveal the actual RWS card illustration
 * with name overlay and keywords.
 */

import { useState, useEffect } from "react";

export interface TarotCardData {
  card_id: string;
  card_name_fr: string;
  card_name_en: string;
  arcana: "major" | "minor";
  suit: string | null;
  number: number | null;
  orientation: "upright" | "reversed";
  orientation_fr: string;
  keywords: string[];
  description_fr: string;
  position_index: number;
  position_name_fr: string;
  position_description: string;
}

interface TarotCardProps {
  card: TarotCardData;
  revealed: boolean;
  revealDelay?: number;
}

export default function TarotCard({
  card,
  revealed,
  revealDelay = 0,
}: TarotCardProps) {
  const [flipped, setFlipped] = useState(false);
  const [imgError, setImgError] = useState(false);

  useEffect(() => {
    if (revealed && !flipped) {
      const timer = setTimeout(() => setFlipped(true), revealDelay);
      return () => clearTimeout(timer);
    }
  }, [revealed, revealDelay, flipped]);

  const isReversed = card.orientation === "reversed";
  const imgSrc = `/tarot/${card.card_id}.jpg`;

  return (
    <div className="flex flex-col items-center gap-2" style={{ width: "155px" }}>
      {/* Position label */}
      <span className="text-xs font-medium text-center leading-tight min-h-[2rem] flex items-center px-1"
        style={{ color: "rgba(192, 180, 255, 0.8)" }}>
        {card.position_name_fr}
      </span>

      {/* Card */}
      <div
        className="relative cursor-pointer group"
        style={{ width: "140px", height: "242px", perspective: "800px" }}
        onClick={() => !flipped && setFlipped(true)}
      >
        <div
          className="absolute inset-0 transition-transform duration-700 ease-in-out"
          style={{
            transformStyle: "preserve-3d",
            transform: flipped ? "rotateY(180deg)" : "rotateY(0deg)",
          }}
        >
          {/* ═══ BACK FACE ═══ */}
          <div
            className="absolute inset-0 rounded-xl overflow-hidden"
            style={{ backfaceVisibility: "hidden" }}
          >
            <div className="absolute inset-0 rounded-xl"
              style={{
                background: "linear-gradient(135deg, #7c3aed 0%, #4f46e5 30%, #7c3aed 50%, #4f46e5 70%, #7c3aed 100%)",
                padding: "2px",
              }}>
              <div className="h-full w-full rounded-[10px] bg-gradient-to-br from-indigo-950 via-purple-950 to-slate-950 flex items-center justify-center relative overflow-hidden">
                {/* Diamond pattern */}
                <div className="absolute inset-3 rounded-lg border border-purple-500/20"
                  style={{
                    background: "repeating-conic-gradient(rgba(139,92,246,0.08) 0% 25%, transparent 0% 50%) 0 0 / 16px 16px",
                  }}
                />
                <div className="absolute inset-5 rounded border border-purple-400/15" />

                {/* Center ornament */}
                <div className="relative z-10 text-center">
                  <div className="text-3xl mb-1 opacity-80" style={{ filter: "drop-shadow(0 0 8px rgba(139,92,246,0.5))" }}>
                    ✦
                  </div>
                  <div className="text-[9px] text-purple-400/50 tracking-[0.25em] uppercase font-serif">
                    AstroVoice
                  </div>
                </div>

                {/* Corner stars */}
                {["top-3 left-3", "top-3 right-3", "bottom-3 left-3", "bottom-3 right-3"].map((pos) => (
                  <div key={pos} className={`absolute ${pos} text-[8px] text-purple-400/30`}>✦</div>
                ))}
              </div>
            </div>
            {/* Hover glow */}
            <div className="absolute inset-0 rounded-xl opacity-0 group-hover:opacity-100 transition-opacity duration-300 pointer-events-none"
              style={{ boxShadow: "0 0 20px rgba(139,92,246,0.3), inset 0 0 20px rgba(139,92,246,0.1)" }}
            />
          </div>

          {/* ═══ FRONT FACE ═══ */}
          <div
            className="absolute inset-0 rounded-xl overflow-hidden"
            style={{
              backfaceVisibility: "hidden",
              transform: "rotateY(180deg)",
            }}
          >
            {/* Gold border */}
            <div className="absolute inset-0 rounded-xl"
              style={{
                background: "linear-gradient(135deg, #d4a843 0%, #b8860b 30%, #d4a843 50%, #b8860b 70%, #d4a843 100%)",
                padding: "2px",
              }}>
              <div className="h-full w-full rounded-[10px] bg-slate-950 relative overflow-hidden flex flex-col">
                {/* Card image */}
                <div className={`flex-1 flex items-center justify-center overflow-hidden ${isReversed ? "rotate-180" : ""}`}>
                  {!imgError ? (
                    <img
                      src={imgSrc}
                      alt={card.card_name_fr}
                      className="w-full h-full object-contain"
                      style={{ padding: "4px 6px 2px" }}
                      onError={() => setImgError(true)}
                      draggable={false}
                    />
                  ) : (
                    <div className="text-4xl opacity-60">🂠</div>
                  )}
                </div>

                {/* Name bar at bottom */}
                <div className="px-2 pb-1.5 pt-0.5 text-center relative z-10"
                  style={{ background: "linear-gradient(to top, rgba(15,15,25,1) 60%, transparent)" }}>
                  <div className="text-[10px] font-semibold leading-tight text-amber-200/90 truncate">
                    {card.card_name_fr}
                  </div>
                </div>

                {/* Reversed badge */}
                {isReversed && (
                  <div className="absolute top-1.5 right-1.5 z-20 px-1.5 py-0.5 rounded text-[8px] font-bold"
                    style={{
                      background: "rgba(220, 38, 38, 0.7)",
                      color: "#fecaca",
                      backdropFilter: "blur(4px)",
                    }}>
                    Renversée
                  </div>
                )}
              </div>
            </div>

            {/* Card glow */}
            <div className="absolute inset-0 rounded-xl pointer-events-none"
              style={{ boxShadow: "0 4px 20px rgba(212,168,67,0.15), 0 0 8px rgba(212,168,67,0.1)" }}
            />
          </div>
        </div>
      </div>

      {/* Keywords (shown after flip) */}
      {flipped && (
        <div className="text-center animate-fade-in space-y-0.5 px-1">
          <div className="text-[10px] leading-snug" style={{ color: "rgba(192, 180, 255, 0.6)" }}>
            {card.keywords.slice(0, 3).join(" · ")}
          </div>
        </div>
      )}
    </div>
  );
}
