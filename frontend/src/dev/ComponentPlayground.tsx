/**
 * ComponentPlayground — Visual test page for all ASTRA cards.
 *
 * Accessible at http://localhost:3000/dev
 * 3 view modes per component:
 * - Standalone : la carte seule
 * - Mode Texte : dans une MessageBubble (comme dans le chat)
 * - Mode Vocal : dans un VoiceAssetsPanel (comme en mode voix)
 */

import { useState } from "react";
import { TarotSpread } from "../components/tarot";
import { NatalChartCard, HoroscopeCard, TransitsCard, CompatibilityCard } from "../components/astro";
import { NumerologyCard, RunesCard, OracleCard, IntuitiveCard } from "../components/voyance";
import MessageBubble from "../components/MessageBubble";
import ToolCallIndicator from "../components/ToolCallIndicator";
import {
  MOCK_TAROT,
  MOCK_NATAL,
  MOCK_HOROSCOPE,
  MOCK_TRANSITS,
  MOCK_COMPATIBILITY,
  MOCK_NUMEROLOGY,
  MOCK_RUNES,
  MOCK_ORACLE,
  MOCK_LENORMAND,
  MOCK_INTUITIVE,
} from "./mock-data";
import type { ChatMessage } from "../types";

type TabId =
  | "tarot" | "natal" | "horoscope" | "transits" | "compat"
  | "numerology" | "runes" | "oracle_generic" | "lenormand" | "intuitive";

type ViewMode = "standalone" | "text" | "voice";

const TABS: Array<{ id: TabId; label: string; emoji: string }> = [
  { id: "tarot",          label: "Tarot",       emoji: "🃏" },
  { id: "natal",          label: "Thème natal",  emoji: "🔮" },
  { id: "horoscope",      label: "Horoscope",    emoji: "♈" },
  { id: "transits",       label: "Transits",     emoji: "🌟" },
  { id: "compat",         label: "Synastrie",    emoji: "💞" },
  { id: "numerology",     label: "Numérologie",  emoji: "🔢" },
  { id: "runes",          label: "Runes",        emoji: "ᚠ" },
  { id: "oracle_generic", label: "Oracle",       emoji: "🌙" },
  { id: "lenormand",      label: "Lenormand",    emoji: "🃏" },
  { id: "intuitive",      label: "Intuitif",     emoji: "✨" },
];

const VIEW_MODES: Array<{ id: ViewMode; label: string; desc: string }> = [
  { id: "standalone", label: "Standalone",   desc: "Carte seule" },
  { id: "text",       label: "Mode Texte",   desc: "Dans MessageBubble" },
  { id: "voice",      label: "Mode Vocal",   desc: "Dans VoiceAssetsPanel" },
];

/** Map tab → tool data needed by MessageBubble's toolData field */
const TOOL_DATA: Record<TabId, Record<string, unknown>> = {
  // Tarot: MessageBubble expects { tirage: { spread_type, ... }, cards, interpretation_guide }
  tarot: {
    tirage: {
      spread_type: MOCK_TAROT.spread_type,
      spread_name_fr: MOCK_TAROT.spread_name_fr,
      spread_description: MOCK_TAROT.spread_description,
      deck: MOCK_TAROT.deck,
      card_count: MOCK_TAROT.card_count,
      question: MOCK_TAROT.question,
    },
    cards: MOCK_TAROT.cards,
    interpretation_guide: MOCK_TAROT.interpretation_guide,
  },
  natal:          MOCK_NATAL as unknown as Record<string, unknown>,
  horoscope:      MOCK_HOROSCOPE as unknown as Record<string, unknown>,
  transits:       MOCK_TRANSITS as unknown as Record<string, unknown>,
  compat:         MOCK_COMPATIBILITY as unknown as Record<string, unknown>,
  numerology:     MOCK_NUMEROLOGY as unknown as Record<string, unknown>,
  runes:          MOCK_RUNES as unknown as Record<string, unknown>,
  oracle_generic: MOCK_ORACLE as unknown as Record<string, unknown>,
  lenormand:      MOCK_LENORMAND as unknown as Record<string, unknown>,
  intuitive:      MOCK_INTUITIVE as unknown as Record<string, unknown>,
};

/** The raw card component per tab */
function CardComponent({ id }: { id: TabId }) {
  if (id === "tarot")          return <TarotSpread data={MOCK_TAROT} />;
  if (id === "natal")          return <NatalChartCard data={MOCK_NATAL} />;
  if (id === "horoscope")      return <HoroscopeCard data={MOCK_HOROSCOPE} />;
  if (id === "transits")       return <TransitsCard data={MOCK_TRANSITS} />;
  if (id === "compat")         return <CompatibilityCard data={MOCK_COMPATIBILITY} />;
  if (id === "numerology")     return <NumerologyCard data={MOCK_NUMEROLOGY} />;
  if (id === "runes")          return <RunesCard data={MOCK_RUNES} />;
  if (id === "oracle_generic") return <OracleCard data={MOCK_ORACLE} />;
  if (id === "lenormand")      return <OracleCard data={MOCK_LENORMAND} />;
  if (id === "intuitive")      return <IntuitiveCard data={MOCK_INTUITIVE} />;
  return null;
}

/** Simulate text chat: MessageBubble with toolData + optional text */
function TextModePreview({ id }: { id: TabId }) {
  const userMsg: ChatMessage = {
    id: "u1", role: "user", content: "Tire-moi les cartes pour ma situation amoureuse", timestamp: Date.now() - 5000,
  };
  const assistantMsg: ChatMessage = {
    id: "a1",
    role: "assistant",
    content: "Voici votre tirage ! Voici ce que les cartes révèlent...",
    timestamp: Date.now(),
    toolData: TOOL_DATA[id],
  };

  return (
    <div className="bg-gray-950 rounded-2xl p-4 border border-gray-800">
      <div className="text-[10px] uppercase tracking-widest text-gray-500 mb-3 flex items-center gap-2">
        <span className="w-2 h-2 rounded-full bg-indigo-500"></span>
        Simulation chat — MessageBubble
      </div>
      {/* Override max-w to give full width to complex visual cards in playground */}
      <style>{`.dev-text-preview .max-w-\\[80\\%\\] { max-width: 100% !important; width: 100%; }`}</style>
      <div className="dev-text-preview">
        <MessageBubble message={userMsg} />
        <MessageBubble message={assistantMsg} />
      </div>
    </div>
  );
}

/** Simulate voice panel: VoiceAssetsPanel-like layout */
function VoiceModePreview({ id }: { id: TabId }) {
  const voiceMsg: ChatMessage = {
    id: "v1",
    role: "assistant",
    content: "",
    timestamp: Date.now(),
    toolData: TOOL_DATA[id],
  };

  const toolName = {
    tarot: "draw_cards", natal: "get_natal_chart", horoscope: "get_horoscope",
    transits: "get_transits", compat: "get_compatibility", numerology: "calculate_numerology",
    runes: "draw_runes", oracle_generic: "draw_oracle", lenormand: "draw_oracle", intuitive: "channel_intuitive",
  }[id];

  return (
    <div className="flex h-[600px] rounded-2xl overflow-hidden border border-gray-800">
      {/* Left — transcript simulation */}
      <div className="w-2/5 bg-gray-950 border-r border-gray-800/50 flex flex-col">
        <div className="px-4 py-3 border-b border-gray-800/50 flex items-center gap-2">
          <div className="text-lg">✨</div>
          <div>
            <h3 className="text-xs font-semibold text-purple-300">ASTRA</h3>
            <div className="flex items-center gap-1.5">
              <div className="h-1.5 w-1.5 rounded-full bg-green-500 voice-pulse"></div>
              <span className="text-[9px] text-gray-500">ASTRA vous écoute...</span>
            </div>
          </div>
        </div>
        <div className="flex-1 p-4 space-y-3 overflow-y-auto">
          <div className="flex justify-end">
            <div className="bg-indigo-600/30 text-indigo-100 rounded-2xl rounded-br-md px-3 py-2 max-w-[85%]">
              <span className="text-[9px] font-medium uppercase tracking-wider opacity-40 block mb-0.5">Vous</span>
              <p className="text-xs">Tire-moi les cartes...</p>
            </div>
          </div>
          <div className="flex justify-start">
            <div className="bg-gray-800/60 text-gray-200 rounded-2xl rounded-bl-md px-3 py-2 max-w-[85%] border border-gray-700/30">
              <span className="text-[9px] font-medium uppercase tracking-wider opacity-40 block mb-0.5">ASTRA</span>
              <p className="text-xs italic opacity-70">Je lance le tirage...</p>
            </div>
          </div>
        </div>
      </div>

      {/* Right — assets panel simulation */}
      <div className="w-3/5 bg-gray-900/50 flex flex-col">
        <div className="px-4 py-3 border-b border-gray-800/50 flex items-center gap-2">
          <div className="text-lg">🔮</div>
          <div>
            <h3 className="text-xs font-semibold text-indigo-300">Consultations</h3>
            <span className="text-[9px] text-gray-500">1 résultat</span>
          </div>
        </div>
        <div className="flex-1 overflow-y-auto px-4 py-4 space-y-3">
          {/* Tool call indicator */}
          <ToolCallIndicator toolCall={{ toolCallId: "mock", toolName }} />
          {/* Visual result */}
          <div className="animate-fade-in-up">
            <MessageBubble message={voiceMsg} />
          </div>
        </div>
      </div>
    </div>
  );
}

export default function ComponentPlayground() {
  const [active, setActive] = useState<TabId>("tarot");
  const [viewMode, setViewMode] = useState<ViewMode>("standalone");

  const tab = TABS.find((t) => t.id === active)!;

  return (
    <div className="min-h-screen bg-gray-950 text-gray-100">
      {/* Header */}
      <div className="border-b border-gray-800 bg-gray-900/90 px-6 py-4 sticky top-0 z-10">
        <div className="max-w-4xl mx-auto flex items-center justify-between">
          <div>
            <h1 className="text-lg font-bold bg-gradient-to-r from-purple-400 to-indigo-400 bg-clip-text text-transparent">
              🔬 ASTRA Dev — Component Playground
            </h1>
            <p className="text-xs text-gray-500 mt-0.5">Tous les composants visuels avec données mock</p>
          </div>
          <a href="/" className="text-xs text-gray-500 hover:text-gray-300 px-3 py-1.5 rounded-lg hover:bg-gray-800 transition-colors">
            ← App
          </a>
        </div>
      </div>

      {/* Tab bar */}
      <div className="border-b border-gray-800 bg-gray-900/50 px-6 overflow-x-auto">
        <div className="max-w-4xl mx-auto flex gap-1 py-2">
          {TABS.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActive(tab.id)}
              className={`flex items-center gap-1.5 px-3 py-2 rounded-lg text-xs font-medium whitespace-nowrap transition-all duration-150 ${
                active === tab.id
                  ? "bg-purple-600/20 text-purple-300 border border-purple-500/30"
                  : "text-gray-400 hover:text-gray-200 hover:bg-gray-800/50"
              }`}
            >
              <span>{tab.emoji}</span>
              <span>{tab.label}</span>
            </button>
          ))}
        </div>
      </div>

      {/* Content */}
      <div className="max-w-4xl mx-auto px-6 py-6">
        {/* Component header + view mode toggle */}
        <div className="flex items-center justify-between mb-5">
          <div className="flex items-center gap-2">
            <span className="text-2xl">{tab.emoji}</span>
            <div>
              <h2 className="text-sm font-semibold text-gray-200">{tab.label}</h2>
              <p className="text-[10px] text-gray-500">Mock data · Aucun appel backend</p>
            </div>
          </div>

          {/* View mode selector */}
          <div className="flex gap-1 p-1 rounded-xl bg-gray-900 border border-gray-800">
            {VIEW_MODES.map((vm) => (
              <button
                key={vm.id}
                onClick={() => setViewMode(vm.id)}
                className={`flex flex-col items-center px-3 py-1.5 rounded-lg text-[10px] font-medium transition-all ${
                  viewMode === vm.id
                    ? "bg-gray-700 text-gray-100"
                    : "text-gray-500 hover:text-gray-300"
                }`}
              >
                <span>{vm.label}</span>
                <span className="opacity-60">{vm.desc}</span>
              </button>
            ))}
          </div>
        </div>

        {/* View content */}
        {viewMode === "standalone" && (
          <div className="max-w-2xl mx-auto">
            <CardComponent id={active} />
          </div>
        )}

        {viewMode === "text" && (
          <div className="max-w-3xl mx-auto">
            <TextModePreview id={active} />
          </div>
        )}

        {viewMode === "voice" && (
          <div className="max-w-4xl mx-auto">
            <VoiceModePreview id={active} />
          </div>
        )}
      </div>
    </div>
  );
}
