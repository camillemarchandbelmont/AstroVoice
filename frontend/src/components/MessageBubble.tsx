/**
 * MessageBubble — Displays a single chat message.
 *
 * User messages: plain text, right-aligned, indigo background.
 * Assistant messages: Markdown (GFM) + visual tool result cards, left-aligned.
 *
 * Visual cards supported:
 * - TarotSpread (draw_cards)
 * - NatalChartCard (get_natal_chart)
 * - TransitsCard (get_transits / get_weekly_transits)
 * - HoroscopeCard (get_horoscope)
 * - CompatibilityCard (get_compatibility)
 * - NumerologyCard (calculate_numerology)
 * - RunesCard (draw_runes)
 * - OracleCard (draw_oracle)
 * - IntuitiveCard (channel_intuitive)
 */

import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import type { ChatMessage } from "../types";
import { TarotSpread } from "./tarot";
import type { TarotSpreadData } from "./tarot";
import { HoroscopeCard, NatalChartCard, TransitsCard, CompatibilityCard } from "./astro";
import type { HoroscopeData, NatalChartData, TransitsData, CompatibilityData } from "./astro";
import { NumerologyCard, RunesCard, OracleCard, IntuitiveCard } from "./voyance";
import type { NumerologyData, RunesData, OracleData, IntuitiveData } from "./voyance";

interface MessageBubbleProps {
  message: ChatMessage;
}

export default function MessageBubble({ message }: MessageBubbleProps) {
  const isUser = message.role === "user";
  const td = message.toolData;

  // ── Tarot ─────────────────────────────────────────────────────────────────
  // Tarot is identified by tirage.spread_type (not present in oracle/runes)
  const tarotData: TarotSpreadData | null =
    !isUser && td?.tirage &&
    (td.tirage as Record<string, unknown>).spread_type != null &&
    td?.cards
      ? ({
          spread_type: (td.tirage as Record<string, unknown>).spread_type as string,
          spread_name_fr: (td.tirage as Record<string, unknown>).spread_name_fr as string,
          spread_description: (td.tirage as Record<string, unknown>).spread_description as string || "",
          deck: (td.tirage as Record<string, unknown>).deck as string,
          card_count: (td.tirage as Record<string, unknown>).card_count as number,
          question: (td.tirage as Record<string, unknown>).question as string | null,
          cards: td.cards as TarotSpreadData["cards"],
          interpretation_guide: td.interpretation_guide as TarotSpreadData["interpretation_guide"],
        })
      : null;

  // ── Horoscope ─────────────────────────────────────────────────────────────
  const horoscopeData: HoroscopeData | null =
    !isUser && td?.type === "horoscope" ? (td as unknown as HoroscopeData) : null;

  // ── Natal chart ────────────────────────────────────────────────────────────
  const natalChartData: NatalChartData | null =
    !isUser && td?.type === "natal_chart" ? (td as unknown as NatalChartData) : null;

  // ── Transits ───────────────────────────────────────────────────────────────
  const transitsData: TransitsData | null =
    !isUser && td?.type === "transits" ? (td as unknown as TransitsData) : null;

  // ── Compatibility ──────────────────────────────────────────────────────────
  const compatibilityData: CompatibilityData | null =
    !isUser && td?.type === "compatibility" ? (td as unknown as CompatibilityData) : null;

  // ── Numerology ─────────────────────────────────────────────────────────────
  // Detected by presence of life_path key
  const numerologyData: NumerologyData | null =
    !isUser && td?.life_path != null ? (td as unknown as NumerologyData) : null;

  // ── Runes ──────────────────────────────────────────────────────────────────
  // Detected by presence of tirage.alphabet === "Elder Futhark"
  const runesData: RunesData | null =
    !isUser && td?.tirage && (td.tirage as Record<string, unknown>).alphabet === "Elder Futhark"
      ? (td as unknown as RunesData)
      : null;

  // ── Oracle ─────────────────────────────────────────────────────────────────
  // Detected by tirage.deck_type in oracle_generic | lenormand
  const oracleData: OracleData | null =
    !isUser &&
    td?.tirage &&
    ["oracle_generic", "lenormand"].includes(
      (td.tirage as Record<string, unknown>).deck_type as string
    )
      ? (td as unknown as OracleData)
      : null;

  // ── Intuitive ──────────────────────────────────────────────────────────────
  // Detected by presence of chakra_analysis key
  const intuitiveData: IntuitiveData | null =
    !isUser && td?.chakra_analysis != null ? (td as unknown as IntuitiveData) : null;

  const hasVisual =
    tarotData || horoscopeData || natalChartData || transitsData || compatibilityData ||
    numerologyData || runesData || oracleData || intuitiveData;

  // Don't render empty assistant messages
  if (!isUser && !message.content && !hasVisual) return null;

  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"} mb-4 gap-2`}>
      {/* Assistant avatar */}
      {!isUser && (
        <div className="flex-shrink-0 mt-1">
          <div className="h-8 w-8 rounded-full bg-gradient-to-br from-purple-600 to-indigo-600 flex items-center justify-center text-sm shadow-lg shadow-purple-500/20">
            ✨
          </div>
        </div>
      )}

      <div
        className={`max-w-[80%] rounded-2xl px-4 py-3 ${
          isUser
            ? "bg-indigo-600 text-white rounded-br-md shadow-lg shadow-indigo-500/10"
            : "bg-gray-800/80 text-gray-100 rounded-bl-md border border-gray-700/50 shadow-lg shadow-gray-900/20"
        }`}
      >
        {isUser ? (
          <p className="text-sm leading-relaxed whitespace-pre-wrap">{message.content}</p>
        ) : (
          <>
            {/* ── Visual tool result cards ─── */}
            {tarotData && <TarotSpread data={tarotData} />}
            {horoscopeData && <HoroscopeCard data={horoscopeData} />}
            {natalChartData && <NatalChartCard data={natalChartData} />}
            {transitsData && <TransitsCard data={transitsData} />}
            {compatibilityData && <CompatibilityCard data={compatibilityData} />}
            {numerologyData && <NumerologyCard data={numerologyData} />}
            {runesData && <RunesCard data={runesData} />}
            {oracleData && <OracleCard data={oracleData} />}
            {intuitiveData && <IntuitiveCard data={intuitiveData} />}

            {/* Separator when visual + text */}
            {hasVisual && message.content && (
              <hr className="my-3 border-gray-600/50" />
            )}

            {/* Text content */}
            {message.content && (
              <div className="text-sm leading-relaxed prose-astro prose prose-invert prose-sm max-w-none prose-table:border-collapse prose-th:border prose-th:border-gray-600 prose-th:px-3 prose-th:py-1.5 prose-th:bg-gray-700/50 prose-th:text-left prose-td:border prose-td:border-gray-600 prose-td:px-3 prose-td:py-1.5">
                <ReactMarkdown remarkPlugins={[remarkGfm]}>
                  {message.content}
                </ReactMarkdown>
              </div>
            )}
          </>
        )}
      </div>

      {/* User avatar */}
      {isUser && (
        <div className="flex-shrink-0 mt-1">
          <div className="h-8 w-8 rounded-full bg-gradient-to-br from-indigo-500 to-blue-600 flex items-center justify-center text-sm shadow-lg shadow-indigo-500/20">
            👤
          </div>
        </div>
      )}
    </div>
  );
}
