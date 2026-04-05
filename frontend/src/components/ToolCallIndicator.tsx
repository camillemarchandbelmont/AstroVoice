/**
 * ToolCallIndicator — Shows when the agent is calling a tool.
 *
 * Displays a themed indicator with animated spinner and
 * tool-specific label. Appears during TOOL_CALL_START events.
 */

import type { ActiveToolCall } from "../types";

interface ToolCallIndicatorProps {
  toolCall: ActiveToolCall;
}

/** Map tool names to user-friendly labels with emoji. */
function getToolLabel(toolName: string): { label: string; gradient: string } {
  const tools: Record<string, { label: string; gradient: string }> = {
    get_natal_chart: {
      label: "🔮 ASTRA calcule votre thème natal...",
      gradient: "from-purple-500/20 to-indigo-500/20",
    },
    get_transits: {
      label: "🌟 ASTRA analyse les transits planétaires...",
      gradient: "from-blue-500/20 to-cyan-500/20",
    },
    get_weekly_transits: {
      label: "📅 ASTRA calcule vos transits de la semaine...",
      gradient: "from-blue-500/20 to-violet-500/20",
    },
    get_horoscope: {
      label: "♈ ASTRA consulte votre horoscope...",
      gradient: "from-amber-500/20 to-orange-500/20",
    },
    get_compatibility: {
      label: "💫 ASTRA analyse votre compatibilité...",
      gradient: "from-pink-500/20 to-rose-500/20",
    },
    draw_cards: {
      label: "🃏 ASTRA tire les cartes...",
      gradient: "from-violet-500/20 to-fuchsia-500/20",
    },
    kb_search: {
      label: "📚 ASTRA consulte ses références...",
      gradient: "from-emerald-500/20 to-teal-500/20",
    },
    memory_read: {
      label: "🧠 ASTRA consulte sa mémoire...",
      gradient: "from-sky-500/20 to-blue-500/20",
    },
    memory_write: {
      label: "🧠 ASTRA mémorise...",
      gradient: "from-sky-500/20 to-blue-500/20",
    },
  };

  // Try exact match, then prefix match for namespaced tools
  const match = tools[toolName];
  if (match) return match;

  // Fallback for unknown tools
  return {
    label: `⚙️ ASTRA utilise ${toolName}...`,
    gradient: "from-gray-500/20 to-gray-600/20",
  };
}

export default function ToolCallIndicator({ toolCall }: ToolCallIndicatorProps) {
  const { label, gradient } = getToolLabel(toolCall.toolName);

  return (
    <div className="flex justify-start mb-4 gap-2">
      {/* Avatar placeholder to align with messages */}
      <div className="flex-shrink-0 mt-1">
        <div className="h-8 w-8 rounded-full bg-gradient-to-br from-purple-600 to-indigo-600 flex items-center justify-center text-sm shadow-lg shadow-purple-500/20 animate-pulse">
          ✨
        </div>
      </div>

      <div className={`bg-gradient-to-r ${gradient} border border-purple-500/20 rounded-2xl rounded-bl-md px-4 py-3 flex items-center gap-3 shimmer`}>
        {/* Animated spinner */}
        <div className="relative h-4 w-4 flex-shrink-0">
          <div className="absolute inset-0 rounded-full border-2 border-purple-500/30"></div>
          <div className="absolute inset-0 rounded-full border-2 border-transparent border-t-purple-400 animate-spin"></div>
        </div>
        <span className="text-sm text-purple-200/90">{label}</span>
      </div>
    </div>
  );
}
