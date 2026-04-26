/**
 * RunesCard — Visual rendering of an Elder Futhark rune spread.
 */

export interface RuneDrawResult {
  position_index: number;
  position_name: string;
  rune_id: string;
  symbol: string;
  name: string;
  name_fr: string;
  aett: string;
  orientation: "upright" | "reversed";
  has_reversed_meaning: boolean;
  keywords: string[];
  meaning: string;
  reversed_meaning: string | null;
  domain: string;
}

export interface RunesData {
  tirage: {
    type: string;
    spread_name: string;
    alphabet: string;
    count: number;
    question: string | null;
    language: string;
  };
  runes: RuneDrawResult[];
  guide: {
    reversed_count: number;
    energy_note: string;
    dominant_themes: string[];
    all_keywords: string[];
  };
}

interface RunesCardProps {
  data: RunesData;
}

const AETT_LABELS: Record<string, { color: string; label: string }> = {
  freyr: { color: "text-amber-300/70", label: "Aett de Freyr" },
  heimdall: { color: "text-sky-300/70", label: "Aett de Heimdall" },
  tyr: { color: "text-rose-300/70", label: "Aett de Tyr" },
};

export default function RunesCard({ data }: RunesCardProps) {
  return (
    <div
      className="my-4 rounded-2xl overflow-hidden"
      style={{
        background:
          "linear-gradient(135deg, rgba(120,53,15,0.2) 0%, rgba(30,27,75,0.3) 50%, rgba(87,83,46,0.1) 100%)",
        border: "1px solid rgba(217,119,6,0.25)",
      }}
    >
      {/* Header */}
      <div
        className="px-5 py-4 text-center"
        style={{ background: "linear-gradient(180deg, rgba(217,119,6,0.1) 0%, transparent 100%)" }}
      >
        <div className="text-3xl mb-2">ᚠ</div>
        <h3 className="text-lg font-bold text-amber-200">{data.tirage.spread_name}</h3>
        <p className="text-xs text-gray-400 mt-0.5">{data.tirage.alphabet}</p>
        {data.tirage.question && (
          <p className="text-xs text-amber-300/60 mt-1 italic">
            &laquo; {data.tirage.question} &raquo;
          </p>
        )}
      </div>

      {/* Runes row */}
      <div
        className={`px-5 py-4 flex justify-center gap-4 flex-wrap`}
      >
        {data.runes.map((rune, i) => {
          const aett = AETT_LABELS[rune.aett] || { color: "text-gray-400", label: rune.aett };
          const isReversed = rune.orientation === "reversed";
          return (
            <div
              key={i}
              className="flex flex-col items-center gap-2"
              style={{ animation: `fade-in-up 0.4s ease-out ${i * 0.12}s both` }}
            >
              {/* Position label */}
              <span className="text-[9px] uppercase tracking-widest text-gray-500">
                {rune.position_name}
              </span>

              {/* Rune stone */}
              <div
                className={`relative flex items-center justify-center rounded-xl ${
                  isReversed ? "rotate-180" : ""
                } transition-all duration-500`}
                style={{
                  width: "72px",
                  height: "88px",
                  background: isReversed
                    ? "linear-gradient(160deg, rgba(239,68,68,0.15) 0%, rgba(120,53,15,0.3) 100%)"
                    : "linear-gradient(160deg, rgba(217,119,6,0.12) 0%, rgba(120,53,15,0.25) 100%)",
                  border: isReversed
                    ? "1px solid rgba(239,68,68,0.3)"
                    : "1px solid rgba(217,119,6,0.3)",
                  boxShadow: isReversed
                    ? "0 0 12px rgba(239,68,68,0.1)"
                    : "0 0 12px rgba(217,119,6,0.08)",
                }}
              >
                <span
                  className={`text-4xl ${isReversed ? "text-red-300/80" : "text-amber-200"}`}
                  style={{ fontFamily: "serif" }}
                >
                  {rune.symbol}
                </span>
                {isReversed && (
                  <div className="absolute top-1 right-1.5">
                    <span className="text-[8px] text-red-400/60">↓</span>
                  </div>
                )}
              </div>

              {/* Rune name */}
              <div className="text-center">
                <p className={`text-xs font-bold ${isReversed ? "text-red-300" : "text-amber-200"}`}>
                  {rune.name_fr}
                </p>
                <p className={`text-[9px] ${aett.color}`}>{aett.label}</p>
                {isReversed && (
                  <p className="text-[8px] text-red-400/70 italic">Renversée</p>
                )}
              </div>
            </div>
          );
        })}
      </div>

      {/* Meanings */}
      <div className="px-5 pb-4 space-y-2">
        {data.runes.map((rune, i) => (
          <div
            key={i}
            className="px-3 py-2.5 rounded-xl"
            style={{
              background: rune.orientation === "reversed"
                ? "rgba(239,68,68,0.05)"
                : "rgba(217,119,6,0.05)",
              border: rune.orientation === "reversed"
                ? "1px solid rgba(239,68,68,0.15)"
                : "1px solid rgba(217,119,6,0.15)",
            }}
          >
            <div className="flex items-center gap-2 mb-1">
              <span className="text-sm">{rune.symbol}</span>
              <span className={`text-xs font-semibold ${
                rune.orientation === "reversed" ? "text-red-300" : "text-amber-200"
              }`}>
                {rune.name_fr}
              </span>
              <span className="text-[9px] text-gray-500">— {rune.position_name}</span>
            </div>
            <p className="text-[11px] text-gray-300 leading-snug">
              {rune.orientation === "reversed" && rune.reversed_meaning
                ? rune.reversed_meaning
                : rune.meaning}
            </p>
            <div className="flex flex-wrap gap-1 mt-1.5">
              {rune.keywords.slice(0, 4).map((kw) => (
                <span
                  key={kw}
                  className="text-[9px] px-1.5 py-0.5 rounded-full bg-amber-500/8 text-amber-300/60 border border-amber-500/10"
                >
                  {kw}
                </span>
              ))}
            </div>
          </div>
        ))}
      </div>

      {/* Guide summary */}
      <div className="px-5 pb-4">
        <div className="px-3 py-2.5 rounded-xl bg-gray-800/30 border border-gray-700/20">
          <p className="text-[10px] text-gray-400 leading-snug">{data.guide.energy_note}</p>
        </div>
      </div>
    </div>
  );
}
