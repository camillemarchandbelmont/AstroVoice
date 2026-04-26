/**
 * OracleCard — Visual rendering of oracle or Lenormand card draws.
 */

export interface OracleCardDraw {
  position_index: number;
  position_name: string;
  card_id: string;
  number: number;
  name: string;
  name_fr: string;
  name_en: string;
  symbol?: string;
  keywords: string[];
  message?: string;   // oracle_generic
  meaning?: string;   // lenormand
  domain?: string;
  key_combinations?: Array<{ with_card: number; meaning: string }>;
  deck: string;
}

export interface OracleData {
  tirage: {
    deck_type: string;
    deck_name: string;
    count: number;
    question: string | null;
    language: string;
  };
  cards: OracleCardDraw[];
  guide: {
    dominant_themes: string[];
    all_keywords: string[];
    note: string;
  };
}

interface OracleCardProps {
  data: OracleData;
}

const DOMAIN_COLORS: Record<string, string> = {
  love: "text-rose-300/70",
  career: "text-amber-300/70",
  health: "text-emerald-300/70",
  spirituality: "text-violet-300/70",
  money: "text-yellow-300/70",
  family: "text-cyan-300/70",
  creativity: "text-orange-300/70",
  transformation: "text-purple-300/70",
  protection: "text-blue-300/70",
  prosperity: "text-green-300/70",
};

function CardItem({ card }: { card: OracleCardDraw }) {
  const isLenormand = card.deck === "lenormand";
  const text = card.message || card.meaning || "";
  const domainColor = card.domain ? (DOMAIN_COLORS[card.domain] || "text-gray-400") : "text-gray-400";

  return (
    <div
      className="px-4 py-3 rounded-xl flex flex-col gap-1.5"
      style={{
        background: "linear-gradient(135deg, rgba(124,58,237,0.07) 0%, rgba(30,27,75,0.15) 100%)",
        border: "1px solid rgba(124,58,237,0.18)",
      }}
    >
      {/* Position */}
      <div className="flex items-center justify-between">
        <span className="text-[9px] uppercase tracking-widest text-gray-500">
          {card.position_name}
        </span>
        {card.domain && (
          <span className={`text-[9px] ${domainColor}`}>{card.domain}</span>
        )}
      </div>

      {/* Card header */}
      <div className="flex items-center gap-3">
        {/* Number badge */}
        <div
          className="flex-shrink-0 flex items-center justify-center rounded-xl font-bold text-violet-200"
          style={{
            width: "44px",
            height: "52px",
            background: "linear-gradient(135deg, rgba(124,58,237,0.2) 0%, rgba(99,102,241,0.15) 100%)",
            border: "1px solid rgba(124,58,237,0.25)",
            fontSize: card.symbol ? "1.4rem" : "1rem",
          }}
        >
          {card.symbol || String(card.number)}
        </div>

        <div className="flex-1 min-w-0">
          <p className="text-sm font-bold text-violet-100">{card.name}</p>
          {/* Keywords */}
          <div className="flex flex-wrap gap-1 mt-1">
            {card.keywords.slice(0, 3).map((kw) => (
              <span
                key={kw}
                className="text-[9px] px-1.5 py-0.5 rounded-full bg-violet-500/8 text-violet-300/60 border border-violet-500/10"
              >
                {kw}
              </span>
            ))}
          </div>
        </div>
      </div>

      {/* Message / meaning */}
      {text && (
        <p className="text-[11px] text-gray-300 leading-snug">{text}</p>
      )}

      {/* Lenormand combinations */}
      {isLenormand && card.key_combinations && card.key_combinations.length > 0 && (
        <div className="mt-1 space-y-1">
          {card.key_combinations.map((combo, i) => (
            <div key={i} className="flex items-start gap-1.5">
              <span className="text-[9px] text-violet-400/60 mt-0.5">+{combo.with_card}</span>
              <p className="text-[10px] text-violet-300/60 italic leading-snug">{combo.meaning}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default function OracleCard({ data }: OracleCardProps) {
  const isLenormand = data.tirage.deck_type === "lenormand";

  return (
    <div
      className="my-4 rounded-2xl overflow-hidden"
      style={{
        background:
          "linear-gradient(135deg, rgba(91,33,182,0.18) 0%, rgba(30,27,75,0.3) 50%, rgba(124,58,237,0.1) 100%)",
        border: "1px solid rgba(124,58,237,0.22)",
      }}
    >
      {/* Header */}
      <div
        className="px-5 py-4 text-center"
        style={{ background: "linear-gradient(180deg, rgba(124,58,237,0.12) 0%, transparent 100%)" }}
      >
        <div className="text-3xl mb-2">{isLenormand ? "🃏" : "🌙"}</div>
        <h3 className="text-lg font-bold text-violet-200">{data.tirage.deck_name}</h3>
        <p className="text-xs text-gray-400 mt-0.5">
          {data.tirage.count} carte{data.tirage.count > 1 ? "s" : ""}
          {isLenormand ? " · Lenormand" : " · Oracle"}
        </p>
        {data.tirage.question && (
          <p className="text-xs text-violet-300/60 mt-1 italic">
            &laquo; {data.tirage.question} &raquo;
          </p>
        )}
      </div>

      {/* Cards */}
      <div className="px-5 pb-3 space-y-2">
        {data.cards.map((card) => (
          <CardItem key={card.card_id + card.position_index} card={card} />
        ))}
      </div>

      {/* Guide note */}
      {data.guide.note && (
        <div className="px-5 pb-4">
          <div className="px-3 py-2 rounded-xl bg-violet-500/5 border border-violet-500/10">
            <p className="text-[10px] text-violet-300/60 leading-snug">{data.guide.note}</p>
          </div>
        </div>
      )}
    </div>
  );
}
