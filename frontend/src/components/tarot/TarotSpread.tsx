/**
 * TarotSpread — Renders a tarot spread layout with sequential card reveals.
 *
 * Adapts layout based on spread type:
 * - single: 1 card centered
 * - three_card: 3 cards in a row
 * - celtic_cross: 10 cards in the classic cross layout
 * - relationship / career: horizontal row
 */

import { useState, useEffect } from "react";
import TarotCard from "./TarotCard";
import type { TarotCardData } from "./TarotCard";

export interface TarotSpreadData {
  spread_type: string;
  spread_name_fr: string;
  spread_description: string;
  deck: string;
  card_count: number;
  question: string | null;
  cards: TarotCardData[];
  interpretation_guide: {
    major_arcana_count: number;
    minor_arcana_count: number;
    major_arcana_note: string;
    reversed_count: number;
    reversed_ratio: string;
    reversed_note: string;
    dominant_elements: string[];
    key_themes: string[];
  };
}

interface TarotSpreadProps {
  data: TarotSpreadData;
  staggerDelay?: number;
}

const REVEAL_BASE_DELAY = 500;

export default function TarotSpread({
  data,
  staggerDelay = REVEAL_BASE_DELAY,
}: TarotSpreadProps) {
  const [revealStarted, setRevealStarted] = useState(false);

  useEffect(() => {
    const timer = setTimeout(() => setRevealStarted(true), 400);
    return () => clearTimeout(timer);
  }, []);

  const { cards, spread_type } = data;

  return (
    <div className="my-5 -mx-1">
      {/* Spread title */}
      <div className="text-center mb-5">
        <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full"
          style={{
            background: "linear-gradient(135deg, rgba(139,92,246,0.12) 0%, rgba(99,102,241,0.08) 100%)",
            border: "1px solid rgba(139,92,246,0.2)",
          }}>
          <span className="text-xs opacity-60">✦</span>
          <h3 className="text-sm font-semibold text-purple-200 tracking-wide">
            {data.spread_name_fr}
          </h3>
          <span className="text-xs opacity-60">✦</span>
        </div>
        {data.question && (
          <p className="text-xs text-gray-400 mt-2 italic">
            &laquo; {data.question} &raquo;
          </p>
        )}
      </div>

      {/* Card layout */}
      <div className="flex justify-center">
        {spread_type === "celtic_cross" ? (
          <CelticCrossLayout
            cards={cards}
            revealed={revealStarted}
            staggerDelay={staggerDelay}
          />
        ) : (
          <RowLayout
            cards={cards}
            revealed={revealStarted}
            staggerDelay={staggerDelay}
          />
        )}
      </div>

      {/* Interpretation guide summary */}
      {revealStarted && (
        <div className="mt-5 mx-auto max-w-sm animate-fade-in">
          <div className="px-4 py-3 rounded-xl text-center space-y-1.5"
            style={{
              background: "linear-gradient(135deg, rgba(139,92,246,0.06) 0%, rgba(99,102,241,0.04) 100%)",
              border: "1px solid rgba(139,92,246,0.12)",
            }}>
            <div className="text-[11px] text-gray-400">
              <span className="text-purple-300/80 font-medium">
                {data.interpretation_guide.major_arcana_count}
              </span>{" "}
              Arcanes Majeurs ·{" "}
              <span className="text-purple-300/80 font-medium">
                {data.interpretation_guide.minor_arcana_count}
              </span>{" "}
              Mineurs ·{" "}
              <span className="text-purple-300/80 font-medium">
                {data.interpretation_guide.reversed_ratio}
              </span>{" "}
              renversées
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

function RowLayout({
  cards,
  revealed,
  staggerDelay,
}: {
  cards: TarotCardData[];
  revealed: boolean;
  staggerDelay: number;
}) {
  return (
    <div className="flex flex-wrap justify-center gap-5">
      {cards.map((card, i) => (
        <TarotCard
          key={card.card_id}
          card={card}
          revealed={revealed}
          revealDelay={i * staggerDelay}
        />
      ))}
    </div>
  );
}

function CelticCrossLayout({
  cards,
  revealed,
  staggerDelay,
}: {
  cards: TarotCardData[];
  revealed: boolean;
  staggerDelay: number;
}) {
  if (cards.length < 10) {
    return (
      <RowLayout cards={cards} revealed={revealed} staggerDelay={staggerDelay} />
    );
  }

  return (
    <div className="relative" style={{ width: "520px", height: "420px" }}>
      {/* Card 1 — Center */}
      <div className="absolute" style={{ left: "160px", top: "115px" }}>
        <TarotCard card={cards[0]} revealed={revealed} revealDelay={0} />
      </div>

      {/* Card 2 — Crossing (rotated) */}
      <div className="absolute" style={{ left: "160px", top: "115px", transform: "rotate(90deg)" }}>
        <TarotCard card={cards[1]} revealed={revealed} revealDelay={staggerDelay} />
      </div>

      {/* Card 3 — Above */}
      <div className="absolute" style={{ left: "160px", top: "0px" }}>
        <TarotCard card={cards[2]} revealed={revealed} revealDelay={2 * staggerDelay} />
      </div>

      {/* Card 4 — Below */}
      <div className="absolute" style={{ left: "160px", top: "240px" }}>
        <TarotCard card={cards[3]} revealed={revealed} revealDelay={3 * staggerDelay} />
      </div>

      {/* Card 5 — Left */}
      <div className="absolute" style={{ left: "10px", top: "115px" }}>
        <TarotCard card={cards[4]} revealed={revealed} revealDelay={4 * staggerDelay} />
      </div>

      {/* Card 6 — Right */}
      <div className="absolute" style={{ left: "310px", top: "115px" }}>
        <TarotCard card={cards[5]} revealed={revealed} revealDelay={5 * staggerDelay} />
      </div>

      {/* Staff column (7-10) — Far right */}
      {[6, 7, 8, 9].map((idx) => (
        <div
          key={cards[idx].card_id}
          className="absolute"
          style={{ left: "430px", top: `${(9 - idx) * 100}px` }}
        >
          <TarotCard card={cards[idx]} revealed={revealed} revealDelay={idx * staggerDelay} />
        </div>
      ))}
    </div>
  );
}
