/**
 * HoroscopeCard — Visual rendering of horoscope data.
 *
 * Shows sign, period, dominant planets, influences with tone indicators,
 * and general energy summary.
 */

export interface HoroscopeData {
  type: "horoscope";
  sign: string;
  sign_symbol: string;
  period: string;
  date: string;
  influences: {
    planet: string;
    aspect: string;
    symbol: string;
    intensity: number;
    domain: string;
    tone: string;
  }[];
  dominant_planets: string[];
  general_tone: string;
}

interface HoroscopeCardProps {
  data: HoroscopeData;
}

const TONE_COLORS: Record<string, { bg: string; text: string; border: string }> = {
  "harmonie et fluidité": { bg: "bg-emerald-500/10", text: "text-emerald-300", border: "border-emerald-500/20" },
  "opportunité favorable": { bg: "bg-teal-500/10", text: "text-teal-300", border: "border-teal-500/20" },
  "fusion intense": { bg: "bg-purple-500/10", text: "text-purple-300", border: "border-purple-500/20" },
  "tension et défi": { bg: "bg-orange-500/10", text: "text-orange-300", border: "border-orange-500/20" },
  "confrontation et conscience": { bg: "bg-red-500/10", text: "text-red-300", border: "border-red-500/20" },
  "ajustement nécessaire": { bg: "bg-amber-500/10", text: "text-amber-300", border: "border-amber-500/20" },
  "légère stimulation": { bg: "bg-blue-500/10", text: "text-blue-300", border: "border-blue-500/20" },
};

const TONE_GLOBAL: Record<string, { emoji: string; color: string }> = {
  "très favorable": { emoji: "✨", color: "text-emerald-300" },
  "favorable": { emoji: "☀️", color: "text-green-300" },
  "mixte — équilibre entre défis et opportunités": { emoji: "⚖️", color: "text-amber-300" },
  "tendu mais stimulant": { emoji: "⚡", color: "text-orange-300" },
  "neutre": { emoji: "🌙", color: "text-gray-300" },
};

function IntensityBar({ value }: { value: number }) {
  return (
    <div className="w-16 h-1.5 rounded-full bg-gray-800 overflow-hidden">
      <div
        className="h-full rounded-full transition-all duration-500"
        style={{
          width: `${Math.max(value * 100, 5)}%`,
          background: value > 0.6
            ? "linear-gradient(90deg, #a78bfa, #c084fc)"
            : value > 0.3
            ? "linear-gradient(90deg, #60a5fa, #818cf8)"
            : "linear-gradient(90deg, #6b7280, #9ca3af)",
        }}
      />
    </div>
  );
}

export default function HoroscopeCard({ data }: HoroscopeCardProps) {
  const globalTone = TONE_GLOBAL[data.general_tone] || { emoji: "🔮", color: "text-purple-300" };

  return (
    <div className="my-4 rounded-2xl overflow-hidden"
      style={{
        background: "linear-gradient(135deg, rgba(88,28,135,0.15) 0%, rgba(30,27,75,0.3) 50%, rgba(88,28,135,0.1) 100%)",
        border: "1px solid rgba(139,92,246,0.2)",
      }}>
      {/* Header */}
      <div className="px-5 py-4 text-center"
        style={{
          background: "linear-gradient(180deg, rgba(139,92,246,0.1) 0%, transparent 100%)",
        }}>
        <div className="text-4xl mb-1">{data.sign_symbol}</div>
        <h3 className="text-lg font-bold text-purple-200">{data.sign}</h3>
        <p className="text-xs text-gray-400 mt-0.5">
          Horoscope {data.period} · {data.date}
        </p>
      </div>

      {/* General tone */}
      <div className="mx-4 mb-3 px-4 py-2.5 rounded-xl text-center"
        style={{
          background: "rgba(139,92,246,0.06)",
          border: "1px solid rgba(139,92,246,0.12)",
        }}>
        <span className="text-sm mr-1.5">{globalTone.emoji}</span>
        <span className={`text-sm font-medium ${globalTone.color}`}>
          Énergie {data.general_tone}
        </span>
      </div>

      {/* Dominant planets */}
      {data.dominant_planets.length > 0 && (
        <div className="px-5 mb-3">
          <p className="text-[10px] uppercase tracking-wider text-gray-500 mb-1.5">
            Planètes dominantes
          </p>
          <div className="flex gap-2">
            {data.dominant_planets.map((planet) => (
              <span key={planet}
                className="px-2.5 py-1 rounded-full text-xs font-medium bg-purple-500/10 text-purple-300 border border-purple-500/20">
                {planet}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Influences */}
      {data.influences.length > 0 && (
        <div className="px-5 pb-4">
          <p className="text-[10px] uppercase tracking-wider text-gray-500 mb-2">
            Influences actives
          </p>
          <div className="space-y-2">
            {data.influences.map((inf, i) => {
              const toneStyle = TONE_COLORS[inf.tone] || {
                bg: "bg-gray-500/10", text: "text-gray-300", border: "border-gray-500/20",
              };
              return (
                <div key={i}
                  className={`flex items-center gap-3 px-3 py-2 rounded-lg ${toneStyle.bg} border ${toneStyle.border}`}>
                  <span className="text-sm w-5 text-center opacity-70">{inf.symbol}</span>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2">
                      <span className={`text-xs font-medium ${toneStyle.text}`}>
                        {inf.planet}
                      </span>
                      <span className="text-[10px] text-gray-500">{inf.aspect}</span>
                    </div>
                    <p className="text-[10px] text-gray-400 truncate">{inf.domain}</p>
                  </div>
                  <IntensityBar value={inf.intensity} />
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}
