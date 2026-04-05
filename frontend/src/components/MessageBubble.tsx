/**
 * MessageBubble — Displays a single chat message.
 *
 * User messages: plain text, right-aligned, indigo background.
 * Assistant messages: Markdown (GFM) with custom prose styling, left-aligned.
 */

import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import type { ChatMessage } from "../types";
import { TarotSpread } from "./tarot";
import type { TarotSpreadData } from "./tarot";

interface MessageBubbleProps {
  message: ChatMessage;
}

export default function MessageBubble({ message }: MessageBubbleProps) {
  const isUser = message.role === "user";

  // Extract tarot spread data if present
  const tarotData: TarotSpreadData | null =
    !isUser && message.toolData?.tirage && message.toolData?.cards
      ? ({
          spread_type: (message.toolData.tirage as Record<string, unknown>).spread_type as string,
          spread_name_fr: (message.toolData.tirage as Record<string, unknown>).spread_name_fr as string,
          spread_description: (message.toolData.tirage as Record<string, unknown>).spread_description as string || "",
          deck: (message.toolData.tirage as Record<string, unknown>).deck as string,
          card_count: (message.toolData.tirage as Record<string, unknown>).card_count as number,
          question: (message.toolData.tirage as Record<string, unknown>).question as string | null,
          cards: message.toolData.cards as TarotSpreadData["cards"],
          interpretation_guide: message.toolData.interpretation_guide as TarotSpreadData["interpretation_guide"],
        })
      : null;

  // Don't render empty assistant messages (placeholder during streaming)
  if (!isUser && !message.content && !tarotData) return null;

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
            {/* Render tarot spread if tool data is attached */}
            {tarotData && <TarotSpread data={tarotData} />}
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
