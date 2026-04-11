/**
 * TransitsCard — Visual rendering of planetary transits data.
 *
 * Shows current date, planetary positions grid, and transit-natal aspects
 * with tone colors and intensity bars.
 */

export interface TransitPosition {
  sign_fr: string;
  sign_symbol: string;
  degree: string;
  absolute_degree: number;
}

export interface TransitNatalAspect {
  transit_planet: string;
  natal_point: string;
  aspect: string;
  symbol: string;
  orb: string;
  intensity: number;
}

export interface TransitsData {
  type: "transits";
  date: string;
  current_positions: Record<string, TransitPosition>;
  transit_natal_aspects: TransitNatalAspect[];
}

interface TransitsCardProps {
  data: TransitsData;
}

function IntensityBar({ value, color }: { value: number; color?: string }) {
  return (
    <div className="w-16 h-1.5 rounded-full bg-gray-800 overflow-hidden">
      <div
        className="h-full rounded-full transition-all duration-500"
        style={{
          width: `${Math.max(value * 100, 5)}%`,
          background:
            color ??
            (value > 0.6
              ? "linear-gradient(90deg, #a78bfa, #c084fc)"
              : value > 0.3
              ? "linear-gradient(90deg, #60a5fa, #818cf8)"
              : "linear-gradient(90deg, #6b7280, #9ca3af)"),
        }}
      />
    </div>
  );
}

const ASPECT_TONE: Record<
  string,
  { bg: string; text: string; border: string; bar: string }
> = {
  Conjonction: {
    bg: "bg-purple-500/10",
    text: "text-purple-300",
    border: "border-purple-500/20",
    bar: "linear-gradient(90deg, #a78bfa, #c084fc)",
  },
  Trigone: {
    bg: "bg-emerald-500/10",
    text: "text-emerald-300",
    border: "border-emerald-500/20",
    bar: "linear-gradient(90deg, #34d399, #6ee7b7)",
  },
  Sextile: {
    bg: "bg-teal-500/10",
    text: "text-teal-300",
    border: "border-teal-500/20",
    bar: "linear-gradient(90deg, #2dd4bf, #5eead4)",
  },
  "Semi-sextile": {
    bg: "bg-blue-500/10",
    text: "text-blue-300",
    border: "border-blue-500/20",
    bar: "linear-gradient(90deg, #60a5fa, #93c5fd)",
  },
  Opposition: {
    bg: "bg-red-500/10",
    text: "text-red-300",
    border: "border-red-500/20",
    bar: "linear-gradient(90deg, #f87171, #fca5a5)",
  },
  "Carré": {
    bg: "bg-orange-500/10",
    text: "text-orange-300",
    border: "border-orange-500/20",
    bar: "linear-gradient(90deg, #fb923c, #fdba74)",
  },
  Quinconce: {
    bg: "bg-amber-500/10",
    text: "text-amber-300",
    border: "border-amber-500/20",
    bar: "linear-gradient(90deg, #fbbf24, #fcd34d)",
  },
};

const DEFAULT_TONE = {
  bg: "bg-gray-500/10",
  text: "text-gray-300",
  border: "border-gray-500/20",
  bar: "linear-gradient(90deg, #6b7280, #9ca3af)",
};

export default function TransitsCard({ data }: TransitsCardProps) {
  const positionEntries = Object.entries(data.current_positions);

  return (
    <div
      className="my-4 rounded-2xl overflow-hidden"
      style={{
        background:
          "linear-gradient(135deg, rgba(88,28,135,0.15) 0%, rgba(30,27,75,0.3) 50%, rgba(88,28,135,0.1) 100%)",
        border: "1px solid rgba(139,92,246,0.2)",
      }}
    >
      {/* Header */}
      <div
        className="px-5 py-4 text-center"
        style={{
          background:
            "linear-gradient(180deg, rgba(139,92,246,0.1) 0%, transparent 100%)",
        }}
      >
        <h3 className="text-lg font-bold text-purple-200">
          Transits Planétaires
        </h3>
        <p className="text-xs text-gray-400 mt-0.5">{data.date}</p>
      </div>

      {/* Current positions grid */}
      {positionEntries.length > 0 && (
        <div className="px-5 mb-3">
          <p className="text-[10px] uppercase tracking-wider text-gray-500 mb-1.5">
            Positions actuelles
          </p>
          <div className="grid grid-cols-2 gap-1.5">
            {positionEntries.map(([name, pos]) => (
              <div
                key={name}
                className="flex items-center gap-2 px-3 py-1.5 rounded-lg"
                style={{
                  background: "rgba(139,92,246,0.06)",
                  border: "1px solid rgba(139,92,246,0.08)",
                }}
              >
                <span className="text-sm text-gray-200 font-medium flex-shrink-0 w-[4.5rem] truncate">
                  {name}
                </span>
                <span className="text-sm text-purple-300">
                  {pos.sign_symbol}
                </span>
                <span className="text-[10px] text-gray-400 truncate">
                  {pos.degree}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Transit-natal aspects */}
      {data.transit_natal_aspects.length > 0 && (
        <div className="px-5 pb-4">
          <p className="text-[10px] uppercase tracking-wider text-gray-500 mb-2">
            Aspects transit-natal
          </p>
          <div className="space-y-2">
            {data.transit_natal_aspects.map((asp, i) => {
              const tone = ASPECT_TONE[asp.aspect] ?? DEFAULT_TONE;
              return (
                <div
                  key={i}
                  className={`flex items-center gap-3 px-3 py-2 rounded-lg ${tone.bg} border ${tone.border}`}
                >
                  <span className="text-sm w-5 text-center opacity-70">
                    {asp.symbol}
                  </span>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2">
                      <span className={`text-xs font-medium ${tone.text}`}>
                        {asp.transit_planet}
                      </span>
                      <span className="text-[10px] text-gray-500">
                        {asp.aspect}
                      </span>
                      <span className="text-[10px] text-gray-400">
                        {asp.natal_point}
                      </span>
                    </div>
                    <p className="text-[10px] text-gray-500 truncate">
                      Orbe {asp.orb}
                    </p>
                  </div>
                  <IntensityBar value={asp.intensity} color={tone.bar} />
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}
