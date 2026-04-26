/**
 * NumerologyCard — Visual rendering of numerology profile.
 *
 * Shows life path, expression, intimate, realization, personal year/month,
 * karmic debts, and master numbers with color-coded indicators.
 */

export interface NumerologyNumber {
  label: string;
  value: number;
  is_master: boolean;
  karmic_debt: number | null;
  meaning: string;
  karmic_meaning: string | null;
}

export interface NumerologyData {
  input: { birth_date: string; birth_name: string; language: string };
  life_path: NumerologyNumber & { components: { day: number; month: number; year: number } };
  expression: NumerologyNumber;
  intimate: NumerologyNumber;
  realization: NumerologyNumber;
  personal_year: { label: string; value: number; year: number; meaning: string };
  personal_month: { label: string; value: number; month: number; meaning: string };
  karmic_debts: Array<{ number: number; meaning: string }>;
  master_numbers_found: number[];
  summary: string;
}

interface NumerologyCardProps {
  data: NumerologyData;
}

const NUMBER_COLORS: Record<number, { bg: string; text: string; border: string; glow: string }> = {
  1:  { bg: "bg-red-500/10",    text: "text-red-300",    border: "border-red-500/20",    glow: "shadow-red-500/10" },
  2:  { bg: "bg-orange-500/10", text: "text-orange-300", border: "border-orange-500/20", glow: "shadow-orange-500/10" },
  3:  { bg: "bg-yellow-500/10", text: "text-yellow-300", border: "border-yellow-500/20", glow: "shadow-yellow-500/10" },
  4:  { bg: "bg-green-500/10",  text: "text-green-300",  border: "border-green-500/20",  glow: "shadow-green-500/10" },
  5:  { bg: "bg-teal-500/10",   text: "text-teal-300",   border: "border-teal-500/20",   glow: "shadow-teal-500/10" },
  6:  { bg: "bg-cyan-500/10",   text: "text-cyan-300",   border: "border-cyan-500/20",   glow: "shadow-cyan-500/10" },
  7:  { bg: "bg-blue-500/10",   text: "text-blue-300",   border: "border-blue-500/20",   glow: "shadow-blue-500/10" },
  8:  { bg: "bg-indigo-500/10", text: "text-indigo-300", border: "border-indigo-500/20", glow: "shadow-indigo-500/10" },
  9:  { bg: "bg-violet-500/10", text: "text-violet-300", border: "border-violet-500/20", glow: "shadow-violet-500/10" },
  11: { bg: "bg-purple-500/15", text: "text-purple-200", border: "border-purple-400/30", glow: "shadow-purple-500/20" },
  22: { bg: "bg-fuchsia-500/15",text: "text-fuchsia-200",border: "border-fuchsia-400/30",glow: "shadow-fuchsia-500/20" },
  33: { bg: "bg-pink-500/15",   text: "text-pink-200",   border: "border-pink-400/30",   glow: "shadow-pink-500/20" },
};

function getColors(n: number) {
  return NUMBER_COLORS[n] || NUMBER_COLORS[1];
}

function NumberBadge({
  value,
  size = "lg",
}: {
  value: number;
  size?: "sm" | "lg";
}) {
  const c = getColors(value);
  const isMaster = [11, 22, 33].includes(value);
  return (
    <div
      className={`flex items-center justify-center rounded-full font-bold ${c.bg} ${c.text} border ${c.border} ${
        size === "lg" ? "h-14 w-14 text-2xl" : "h-8 w-8 text-sm"
      } ${isMaster ? "ring-1 ring-offset-1 ring-offset-transparent ring-current/30" : ""}`}
    >
      {value}
    </div>
  );
}

function NumberRow({ num }: { num: NumerologyNumber }) {
  const c = getColors(num.value);
  return (
    <div
      className={`flex items-start gap-3 p-3 rounded-xl ${c.bg} border ${c.border}`}
    >
      <NumberBadge value={num.value} size="sm" />
      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-2">
          <span className={`text-xs font-semibold ${c.text}`}>
            {num.label}
          </span>
          {num.is_master && (
            <span className="text-[9px] px-1.5 py-0.5 rounded-full bg-current/10 text-current font-bold tracking-wider">
              MAÎTRE
            </span>
          )}
          {num.karmic_debt && (
            <span className="text-[9px] px-1.5 py-0.5 rounded-full bg-amber-500/10 text-amber-300 font-medium">
              Dette {num.karmic_debt}
            </span>
          )}
        </div>
        <p className="text-[11px] text-gray-400 mt-0.5 leading-snug line-clamp-2">
          {num.meaning}
        </p>
        {num.karmic_meaning && (
          <p className="text-[10px] text-amber-400/70 mt-0.5 italic leading-snug">
            {num.karmic_meaning}
          </p>
        )}
      </div>
    </div>
  );
}

export default function NumerologyCard({ data }: NumerologyCardProps) {
  const hasMasters = data.master_numbers_found.length > 0;
  const hasKarmic = data.karmic_debts.length > 0;

  return (
    <div
      className="my-4 rounded-2xl overflow-hidden"
      style={{
        background:
          "linear-gradient(135deg, rgba(99,102,241,0.15) 0%, rgba(30,27,75,0.3) 50%, rgba(139,92,246,0.1) 100%)",
        border: "1px solid rgba(139,92,246,0.2)",
      }}
    >
      {/* Header */}
      <div
        className="px-5 py-4 text-center"
        style={{ background: "linear-gradient(180deg, rgba(99,102,241,0.12) 0%, transparent 100%)" }}
      >
        <div className="text-3xl mb-2">🔢</div>
        <h3 className="text-lg font-bold text-indigo-200">Profil Numérologique</h3>
        <p className="text-xs text-gray-400 mt-0.5">
          {data.input.birth_name} · {data.input.birth_date}
        </p>
      </div>

      {/* Life Path — hero */}
      <div className="mx-5 mb-4">
        <div
          className="flex items-center gap-4 px-5 py-4 rounded-2xl"
          style={{
            background: "linear-gradient(135deg, rgba(99,102,241,0.15) 0%, rgba(139,92,246,0.08) 100%)",
            border: "1px solid rgba(99,102,241,0.25)",
          }}
        >
          <NumberBadge value={data.life_path.value} size="lg" />
          <div className="flex-1">
            <div className="flex items-center gap-2">
              <span className="text-sm font-bold text-white">{data.life_path.label}</span>
              {data.life_path.is_master && (
                <span className="text-[9px] px-2 py-0.5 rounded-full bg-purple-500/20 text-purple-300 font-bold tracking-widest">
                  NOMBRE MAÎTRE
                </span>
              )}
            </div>
            <p className="text-[11px] text-gray-300 mt-0.5 leading-snug">
              {data.life_path.meaning}
            </p>
            <div className="flex gap-3 mt-1.5 text-[10px] text-gray-500">
              <span>Jour: <strong className="text-gray-400">{data.life_path.components.day}</strong></span>
              <span>Mois: <strong className="text-gray-400">{data.life_path.components.month}</strong></span>
              <span>Année: <strong className="text-gray-400">{data.life_path.components.year}</strong></span>
            </div>
          </div>
        </div>
      </div>

      {/* Other numbers grid */}
      <div className="px-5 mb-3 space-y-2">
        <NumberRow num={data.expression} />
        <NumberRow num={data.intimate} />
        <NumberRow num={data.realization} />
      </div>

      {/* Personal cycles */}
      <div className="px-5 mb-3 grid grid-cols-2 gap-2">
        {[data.personal_year, data.personal_month].map((cycle) => (
          <div
            key={cycle.label}
            className="px-3 py-2.5 rounded-xl text-center"
            style={{ background: "rgba(99,102,241,0.06)", border: "1px solid rgba(99,102,241,0.12)" }}
          >
            <div className={`text-xl font-bold ${getColors(cycle.value).text}`}>
              {cycle.value}
            </div>
            <p className="text-[10px] text-gray-500 mt-0.5">{cycle.label}</p>
            <p className="text-[10px] text-gray-400 mt-0.5 line-clamp-1">{cycle.meaning.split("—")[0]}</p>
          </div>
        ))}
      </div>

      {/* Karmic debts */}
      {hasKarmic && (
        <div className="px-5 mb-3">
          <p className="text-[10px] uppercase tracking-wider text-amber-500/80 mb-1.5">
            ⚠️ Dettes karmiques détectées
          </p>
          <div className="space-y-1.5">
            {data.karmic_debts.map((k) => (
              <div
                key={k.number}
                className="flex items-start gap-2 px-3 py-2 rounded-lg bg-amber-500/5 border border-amber-500/15"
              >
                <span className="text-xs font-bold text-amber-400 shrink-0">{k.number}</span>
                <p className="text-[10px] text-amber-300/70 leading-snug">{k.meaning}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Master numbers badge */}
      {hasMasters && (
        <div className="px-5 mb-4">
          <div className="flex items-center gap-2 px-3 py-2 rounded-lg bg-purple-500/8 border border-purple-500/15">
            <span className="text-purple-300 text-sm">✦</span>
            <p className="text-[10px] text-purple-300/80">
              Nombres Maîtres présents :{" "}
              <strong>{data.master_numbers_found.join(", ")}</strong> — Potentiel spirituel élevé.
            </p>
          </div>
        </div>
      )}
    </div>
  );
}
