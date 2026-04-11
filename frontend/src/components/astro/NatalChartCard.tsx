/**
 * NatalChartCard — Visual rendering of natal chart data.
 *
 * Shows birth data, Big Three (Sun, Moon, Ascendant), planet positions table,
 * and top aspects with intensity bars.
 */

export interface NatalChartPlanet {
  sign_fr: string;
  sign_symbol: string;
  degree: string;
  absolute_degree: number;
  house: number;
  house_meaning: string;
}

export interface NatalChartAspect {
  planet_a: string;
  planet_b: string;
  aspect: string;
  symbol: string;
  orb: string;
  intensity: number;
}

export interface NatalChartData {
  type: "natal_chart";
  birth_data: {
    date: string;
    time: string;
    time_known: boolean;
    place: string;
    latitude: number;
    longitude: number;
    timezone: string;
  };
  planets: Record<string, NatalChartPlanet>;
  houses: {
    ascendant: { sign_fr: string; sign_symbol: string; degree: string };
    midheaven: { sign_fr: string; sign_symbol: string; degree: string };
    house_system: string;
    cusps: number[];
  };
  aspects: NatalChartAspect[];
}

interface NatalChartCardProps {
  data: NatalChartData;
}

function IntensityBar({ value }: { value: number }) {
  return (
    <div className="w-16 h-1.5 rounded-full bg-gray-800 overflow-hidden">
      <div
        className="h-full rounded-full transition-all duration-500"
        style={{
          width: `${Math.max(value * 100, 5)}%`,
          background:
            value > 0.6
              ? "linear-gradient(90deg, #a78bfa, #c084fc)"
              : value > 0.3
              ? "linear-gradient(90deg, #60a5fa, #818cf8)"
              : "linear-gradient(90deg, #6b7280, #9ca3af)",
        }}
      />
    </div>
  );
}

const ASPECT_COLORS: Record<string, { bg: string; text: string; border: string }> = {
  Conjonction: { bg: "bg-purple-500/10", text: "text-purple-300", border: "border-purple-500/20" },
  Trigone: { bg: "bg-emerald-500/10", text: "text-emerald-300", border: "border-emerald-500/20" },
  Sextile: { bg: "bg-teal-500/10", text: "text-teal-300", border: "border-teal-500/20" },
  "Semi-sextile": { bg: "bg-blue-500/10", text: "text-blue-300", border: "border-blue-500/20" },
  Opposition: { bg: "bg-red-500/10", text: "text-red-300", border: "border-red-500/20" },
  "Carré": { bg: "bg-orange-500/10", text: "text-orange-300", border: "border-orange-500/20" },
  Quinconce: { bg: "bg-amber-500/10", text: "text-amber-300", border: "border-amber-500/20" },
};

export default function NatalChartCard({ data }: NatalChartCardProps) {
  const sun = data.planets["Soleil"];
  const moon = data.planets["Lune"];
  const asc = data.houses.ascendant;

  const topAspects = [...data.aspects]
    .sort((a, b) => b.intensity - a.intensity)
    .slice(0, 5);

  const planetEntries = Object.entries(data.planets);

  return (
    <div
      className="my-4 rounded-2xl overflow-hidden"
      style={{
        background:
          "linear-gradient(135deg, rgba(88,28,135,0.15) 0%, rgba(30,27,75,0.3) 50%, rgba(88,28,135,0.1) 100%)",
        border: "1px solid rgba(139,92,246,0.2)",
      }}
    >
      {/* Header — birth data */}
      <div
        className="px-5 py-4 text-center"
        style={{
          background:
            "linear-gradient(180deg, rgba(139,92,246,0.1) 0%, transparent 100%)",
        }}
      >
        <h3 className="text-lg font-bold text-purple-200">
          Carte Natale
        </h3>
        <p className="text-xs text-gray-400 mt-0.5">
          {data.birth_data.date}
          {data.birth_data.time_known ? ` ${data.birth_data.time}` : ""}
          {" — "}
          {data.birth_data.place}
        </p>
      </div>

      {/* Big Three */}
      <div className="mx-4 mb-3 grid grid-cols-3 gap-2">
        {[
          { label: "Soleil", symbol: sun?.sign_symbol, sign: sun?.sign_fr },
          { label: "Lune", symbol: moon?.sign_symbol, sign: moon?.sign_fr },
          { label: "Ascendant", symbol: asc?.sign_symbol, sign: asc?.sign_fr },
        ].map((item) => (
          <div
            key={item.label}
            className="px-3 py-2.5 rounded-xl text-center"
            style={{
              background: "rgba(139,92,246,0.06)",
              border: "1px solid rgba(139,92,246,0.12)",
            }}
          >
            <div className="text-2xl mb-0.5">{item.symbol ?? "?"}</div>
            <p className="text-[10px] uppercase tracking-wider text-gray-500">
              {item.label}
            </p>
            <p className="text-xs font-medium text-purple-200">
              {item.sign ?? "—"}
            </p>
          </div>
        ))}
      </div>

      {/* Planet positions table */}
      {planetEntries.length > 0 && (
        <div className="px-5 mb-3">
          <p className="text-[10px] uppercase tracking-wider text-gray-500 mb-1.5">
            Positions des planètes
          </p>
          <div className="rounded-lg overflow-hidden border border-gray-700/30">
            <table className="w-full text-xs">
              <thead>
                <tr className="bg-gray-800/50 text-gray-400">
                  <th className="text-left px-3 py-1.5 font-medium">Planète</th>
                  <th className="text-left px-3 py-1.5 font-medium">Signe</th>
                  <th className="text-left px-3 py-1.5 font-medium">Degré</th>
                  <th className="text-right px-3 py-1.5 font-medium">Maison</th>
                </tr>
              </thead>
              <tbody>
                {planetEntries.map(([name, planet]) => (
                  <tr
                    key={name}
                    className="border-t border-gray-700/20 hover:bg-gray-800/30"
                  >
                    <td className="px-3 py-1.5 text-gray-200">{name}</td>
                    <td className="px-3 py-1.5 text-purple-300">
                      {planet.sign_symbol} {planet.sign_fr}
                    </td>
                    <td className="px-3 py-1.5 text-gray-400">
                      {planet.degree}
                    </td>
                    <td className="px-3 py-1.5 text-right text-gray-400">
                      {planet.house}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Top 5 aspects */}
      {topAspects.length > 0 && (
        <div className="px-5 pb-4">
          <p className="text-[10px] uppercase tracking-wider text-gray-500 mb-2">
            Aspects majeurs
          </p>
          <div className="space-y-2">
            {topAspects.map((asp, i) => {
              const style = ASPECT_COLORS[asp.aspect] || {
                bg: "bg-gray-500/10",
                text: "text-gray-300",
                border: "border-gray-500/20",
              };
              return (
                <div
                  key={i}
                  className={`flex items-center gap-3 px-3 py-2 rounded-lg ${style.bg} border ${style.border}`}
                >
                  <span className="text-sm w-5 text-center opacity-70">
                    {asp.symbol}
                  </span>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2">
                      <span className={`text-xs font-medium ${style.text}`}>
                        {asp.planet_a} — {asp.planet_b}
                      </span>
                    </div>
                    <p className="text-[10px] text-gray-400 truncate">
                      {asp.aspect} (orbe {asp.orb})
                    </p>
                  </div>
                  <IntensityBar value={asp.intensity} />
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}
