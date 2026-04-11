/**
 * CompatibilityCard — Visual rendering of astrological compatibility data.
 *
 * Shows both persons' sun signs, score gauges for each domain,
 * and top cross-aspects with harmonious/tense tone coloring.
 */

export interface CompatibilityScore {
  score: number;
  nb_aspects_harmonieux: number;
  nb_aspects_tendus: number;
  details_harmonieux: string[];
  details_tendus: string[];
}

export interface CrossAspect {
  planet_a: string;
  planet_b: string;
  aspect: string;
  symbol: string;
  orb: string;
  intensity: number;
}

export interface CompatibilityData {
  type: "compatibility";
  focus: string;
  person_a: {
    birth_date: string;
    sun_sign: string;
    moon_sign: string;
  };
  person_b: {
    birth_date: string;
    sun_sign: string;
    moon_sign: string;
  };
  scores: Record<string, CompatibilityScore>;
  cross_aspects: CrossAspect[];
}

interface CompatibilityCardProps {
  data: CompatibilityData;
}

/* Sign name (French) to symbol mapping */
const SIGN_SYMBOLS: Record<string, string> = {
  "Bélier": "\u2648",
  Taureau: "\u2649",
  Gémeaux: "\u264A",
  Cancer: "\u264B",
  Lion: "\u264C",
  Vierge: "\u264D",
  Balance: "\u264E",
  Scorpion: "\u264F",
  Sagittaire: "\u2650",
  Capricorne: "\u2651",
  Verseau: "\u2652",
  Poissons: "\u2653",
};

/* Harmonious aspects (green tones) vs tense (red/orange tones) */
const HARMONIOUS = new Set(["Trigone", "Sextile", "Semi-sextile", "Conjonction"]);

function scoreColor(score: number): string {
  if (score >= 70) return "#34d399"; // emerald
  if (score >= 40) return "#fbbf24"; // amber
  return "#f87171"; // red
}

function scoreBgClass(score: number): string {
  if (score >= 70) return "text-emerald-300";
  if (score >= 40) return "text-amber-300";
  return "text-red-300";
}

const DOMAIN_LABELS: Record<string, string> = {
  amour: "Amour",
  travail: "Travail",
  general: "Général",
};

function ScoreGauge({ label, score }: { label: string; score: number }) {
  const color = scoreColor(score);
  const radius = 36;
  const circumference = Math.PI * radius; // semi-circle
  const offset = circumference - (score / 100) * circumference;

  return (
    <div className="flex flex-col items-center">
      <svg width="88" height="52" viewBox="0 0 88 52" className="overflow-visible">
        {/* Background arc */}
        <path
          d="M 8 48 A 36 36 0 0 1 80 48"
          fill="none"
          stroke="rgba(107,114,128,0.3)"
          strokeWidth="6"
          strokeLinecap="round"
        />
        {/* Score arc */}
        <path
          d="M 8 48 A 36 36 0 0 1 80 48"
          fill="none"
          stroke={color}
          strokeWidth="6"
          strokeLinecap="round"
          strokeDasharray={`${circumference}`}
          strokeDashoffset={`${offset}`}
          className="transition-all duration-700"
        />
        {/* Score text */}
        <text
          x="44"
          y="44"
          textAnchor="middle"
          className="text-lg font-bold"
          fill={color}
          fontSize="18"
        >
          {score}%
        </text>
      </svg>
      <p className={`text-xs font-medium mt-1 ${scoreBgClass(score)}`}>
        {label}
      </p>
    </div>
  );
}

function IntensityBar({ value, harmonious }: { value: number; harmonious: boolean }) {
  return (
    <div className="w-16 h-1.5 rounded-full bg-gray-800 overflow-hidden">
      <div
        className="h-full rounded-full transition-all duration-500"
        style={{
          width: `${Math.max(value * 100, 5)}%`,
          background: harmonious
            ? "linear-gradient(90deg, #34d399, #6ee7b7)"
            : "linear-gradient(90deg, #fb923c, #f87171)",
        }}
      />
    </div>
  );
}

export default function CompatibilityCard({ data }: CompatibilityCardProps) {
  const symA = SIGN_SYMBOLS[data.person_a.sun_sign] ?? "?";
  const symB = SIGN_SYMBOLS[data.person_b.sun_sign] ?? "?";

  const topAspects = [...data.cross_aspects]
    .sort((a, b) => b.intensity - a.intensity)
    .slice(0, 5);

  const scoreEntries = Object.entries(data.scores);

  return (
    <div
      className="my-4 rounded-2xl overflow-hidden"
      style={{
        background:
          "linear-gradient(135deg, rgba(88,28,135,0.15) 0%, rgba(30,27,75,0.3) 50%, rgba(88,28,135,0.1) 100%)",
        border: "1px solid rgba(139,92,246,0.2)",
      }}
    >
      {/* Header — both persons' signs */}
      <div
        className="px-5 py-4 text-center"
        style={{
          background:
            "linear-gradient(180deg, rgba(139,92,246,0.1) 0%, transparent 100%)",
        }}
      >
        <div className="flex items-center justify-center gap-3 text-3xl mb-1">
          <span>{symA}</span>
          <span className="text-pink-400 text-xl">&hearts;</span>
          <span>{symB}</span>
        </div>
        <h3 className="text-lg font-bold text-purple-200">Compatibilité</h3>
        <p className="text-xs text-gray-400 mt-0.5">
          {data.person_a.sun_sign} &amp; {data.person_b.sun_sign}
        </p>
      </div>

      {/* Score gauges */}
      {scoreEntries.length > 0 && (
        <div className="mx-4 mb-3 flex justify-center gap-4">
          {scoreEntries.map(([key, s]) => (
            <ScoreGauge
              key={key}
              label={DOMAIN_LABELS[key] ?? key}
              score={s.score}
            />
          ))}
        </div>
      )}

      {/* Aspect counts summary */}
      {scoreEntries.length > 0 && (
        <div className="mx-4 mb-3 grid grid-cols-3 gap-2">
          {scoreEntries.map(([key, s]) => (
            <div
              key={key}
              className="px-3 py-2 rounded-xl text-center"
              style={{
                background: "rgba(139,92,246,0.06)",
                border: "1px solid rgba(139,92,246,0.12)",
              }}
            >
              <p className="text-[10px] uppercase tracking-wider text-gray-500 mb-0.5">
                {DOMAIN_LABELS[key] ?? key}
              </p>
              <p className="text-[10px]">
                <span className="text-emerald-400">{s.nb_aspects_harmonieux} harmonieux</span>
                {" / "}
                <span className="text-orange-400">{s.nb_aspects_tendus} tendus</span>
              </p>
            </div>
          ))}
        </div>
      )}

      {/* Top 5 cross aspects */}
      {topAspects.length > 0 && (
        <div className="px-5 pb-4">
          <p className="text-[10px] uppercase tracking-wider text-gray-500 mb-2">
            Aspects croisés majeurs
          </p>
          <div className="space-y-2">
            {topAspects.map((asp, i) => {
              const isHarmonious = HARMONIOUS.has(asp.aspect);
              const bg = isHarmonious ? "bg-emerald-500/10" : "bg-orange-500/10";
              const border = isHarmonious
                ? "border-emerald-500/20"
                : "border-orange-500/20";
              const text = isHarmonious ? "text-emerald-300" : "text-orange-300";
              return (
                <div
                  key={i}
                  className={`flex items-center gap-3 px-3 py-2 rounded-lg ${bg} border ${border}`}
                >
                  <span className="text-sm w-5 text-center opacity-70">
                    {asp.symbol}
                  </span>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2">
                      <span className={`text-xs font-medium ${text}`}>
                        {asp.planet_a} — {asp.planet_b}
                      </span>
                    </div>
                    <p className="text-[10px] text-gray-400 truncate">
                      {asp.aspect} (orbe {asp.orb})
                    </p>
                  </div>
                  <IntensityBar value={asp.intensity} harmonious={isHarmonious} />
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}
