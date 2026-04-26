/**
 * IntuitiveCard — Visual rendering of chakra & intuitive guidance framework.
 */

export interface ChakraDetail {
  chakra_id: string;
  number: number;
  name: string;
  color: string;
  element: string;
  themes: string[];
  guiding_question: string;
}

export interface IntuitiveData {
  input: {
    intention: string;
    energy_note: string | null;
    language: string;
  };
  chakra_analysis: {
    relevant_chakras: ChakraDetail[];
    energy_axes: Array<{
      axis_id: string;
      description: string;
      chakras: string[];
    }>;
  };
  domains_involved: string[];
  kb_search_suggestions: string[];
  agent_instructions: Record<string, string>;
}

interface IntuitiveCardProps {
  data: IntuitiveData;
}

const CHAKRA_VISUAL: Record<string, { emoji: string; gradient: string; border: string; text: string }> = {
  muladhara:    { emoji: "🔴", gradient: "from-red-500/15 to-red-900/10",     border: "border-red-500/25",    text: "text-red-300" },
  svadhisthana: { emoji: "🟠", gradient: "from-orange-500/15 to-orange-900/10",border: "border-orange-500/25",text: "text-orange-300" },
  manipura:     { emoji: "🟡", gradient: "from-yellow-500/15 to-yellow-900/10",border: "border-yellow-500/25",text: "text-yellow-300" },
  anahata:      { emoji: "💚", gradient: "from-green-500/15 to-green-900/10",  border: "border-green-500/25",  text: "text-green-300" },
  vishuddha:    { emoji: "🔵", gradient: "from-blue-500/15 to-blue-900/10",    border: "border-blue-500/25",   text: "text-blue-300" },
  ajna:         { emoji: "🟣", gradient: "from-indigo-500/15 to-indigo-900/10",border: "border-indigo-500/25", text: "text-indigo-300" },
  sahasrara:    { emoji: "⚪", gradient: "from-violet-500/15 to-violet-900/10",border: "border-violet-500/25", text: "text-violet-300" },
};

function ChakraItem({ chakra }: { chakra: ChakraDetail }) {
  const visual = CHAKRA_VISUAL[chakra.chakra_id] || {
    emoji: "✦",
    gradient: "from-purple-500/15 to-purple-900/10",
    border: "border-purple-500/25",
    text: "text-purple-300",
  };

  return (
    <div
      className={`px-4 py-3 rounded-xl bg-gradient-to-br ${visual.gradient} border ${visual.border}`}
    >
      <div className="flex items-start gap-3">
        {/* Chakra circle */}
        <div
          className="flex-shrink-0 flex items-center justify-center rounded-full text-xl"
          style={{ width: "44px", height: "44px" }}
        >
          {visual.emoji}
        </div>

        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2">
            <span className={`text-sm font-bold ${visual.text}`}>{chakra.name}</span>
            <span className="text-[9px] text-gray-500 capitalize">{chakra.element}</span>
          </div>
          {/* Themes */}
          <div className="flex flex-wrap gap-1 mt-1">
            {chakra.themes.slice(0, 4).map((theme) => (
              <span
                key={theme}
                className="text-[9px] px-1.5 py-0.5 rounded-full bg-current/5 text-current border border-current/10"
                style={{ color: "inherit" }}
              >
                <span className={visual.text}>{theme}</span>
              </span>
            ))}
          </div>
          {/* Guiding question */}
          <p className="text-[10px] text-gray-400 mt-1.5 italic leading-snug">
            ❓ {chakra.guiding_question}
          </p>
        </div>
      </div>
    </div>
  );
}

export default function IntuitiveCard({ data }: IntuitiveCardProps) {
  return (
    <div
      className="my-4 rounded-2xl overflow-hidden"
      style={{
        background:
          "linear-gradient(135deg, rgba(20,184,166,0.12) 0%, rgba(30,27,75,0.3) 50%, rgba(124,58,237,0.08) 100%)",
        border: "1px solid rgba(20,184,166,0.2)",
      }}
    >
      {/* Header */}
      <div
        className="px-5 py-4 text-center"
        style={{ background: "linear-gradient(180deg, rgba(20,184,166,0.1) 0%, transparent 100%)" }}
      >
        <div className="text-3xl mb-2">✨</div>
        <h3 className="text-lg font-bold text-teal-200">Guidance Intuitive</h3>
        <p className="text-xs text-gray-400 mt-0.5">Analyse Chakrale</p>
        {data.input.energy_note && (
          <p className="text-xs text-teal-300/60 mt-1 italic">
            &laquo; {data.input.energy_note} &raquo;
          </p>
        )}
      </div>

      {/* Intention */}
      <div className="px-5 mb-3">
        <div
          className="px-3 py-2.5 rounded-xl"
          style={{
            background: "rgba(20,184,166,0.06)",
            border: "1px solid rgba(20,184,166,0.15)",
          }}
        >
          <p className="text-[10px] uppercase tracking-widest text-teal-500/70 mb-1">Intention</p>
          <p className="text-[12px] text-gray-200 leading-relaxed">{data.input.intention}</p>
        </div>
      </div>

      {/* Relevant chakras */}
      <div className="px-5 mb-3">
        <p className="text-[10px] uppercase tracking-widest text-teal-500/70 mb-2">
          Chakras Activés
        </p>
        <div className="space-y-2">
          {data.chakra_analysis.relevant_chakras.map((chakra) => (
            <ChakraItem key={chakra.chakra_id} chakra={chakra} />
          ))}
        </div>
      </div>

      {/* Energy axes */}
      {data.chakra_analysis.energy_axes.length > 0 && (
        <div className="px-5 mb-3">
          <p className="text-[10px] uppercase tracking-widest text-teal-500/70 mb-1.5">
            Axes Énergétiques
          </p>
          <div className="space-y-1.5">
            {data.chakra_analysis.energy_axes.map((axis) => (
              <div
                key={axis.axis_id}
                className="px-3 py-2 rounded-lg"
                style={{
                  background: "rgba(20,184,166,0.04)",
                  border: "1px solid rgba(20,184,166,0.1)",
                }}
              >
                <p className="text-[11px] text-teal-200/70 leading-snug">{axis.description}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Domains */}
      {data.domains_involved.length > 0 && (
        <div className="px-5 pb-4">
          <p className="text-[10px] uppercase tracking-widest text-teal-500/70 mb-1.5">
            Domaines de Vie Impliqués
          </p>
          <div className="flex flex-wrap gap-1.5">
            {data.domains_involved.map((domain) => (
              <span
                key={domain}
                className="text-[10px] px-2 py-1 rounded-full bg-teal-500/8 text-teal-300/70 border border-teal-500/15 capitalize"
              >
                {domain}
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
