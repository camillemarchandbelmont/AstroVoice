/**
 * VoiceAssetsPanel — Right panel showing visual tool results during voice mode.
 *
 * Displays tarot cards, natal charts, and other visual assets as they arrive.
 */

import { useEffect, useRef } from "react";
import MessageBubble from "./MessageBubble";
import ToolCallIndicator from "./ToolCallIndicator";
import type { ChatMessage, ActiveToolCall } from "../types";

interface VoiceAssetsPanelProps {
  messages: ChatMessage[];
  activeToolCall: ActiveToolCall | null;
}

export default function VoiceAssetsPanel({
  messages,
  activeToolCall,
}: VoiceAssetsPanelProps) {
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, activeToolCall]);

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div className="flex items-center gap-3 px-5 py-4 border-b border-gray-800/50">
        <div className="text-xl">🔮</div>
        <div>
          <h2 className="text-sm font-semibold text-indigo-300">Consultations</h2>
          <span className="text-[10px] text-gray-500">
            {messages.length > 0
              ? `${messages.length} résultat${messages.length > 1 ? "s" : ""}`
              : "Les résultats apparaîtront ici"}
          </span>
        </div>
      </div>

      {/* Assets area */}
      <div className="flex-1 overflow-y-auto px-4 py-4">
        {messages.length === 0 && !activeToolCall && (
          <div className="text-center py-16">
            <div className="text-5xl mb-4 opacity-30">🃏</div>
            <p className="text-gray-500 text-sm mb-1">Aucun résultat pour le moment</p>
            <p className="text-gray-600 text-xs">
              Les tirages de tarot, thèmes natals et autres<br />
              consultations s'afficheront ici
            </p>
          </div>
        )}

        <div className="space-y-4">
          {messages.map((msg) => (
            <div key={msg.id} className="animate-fade-in-up">
              <MessageBubble message={msg} />
            </div>
          ))}

          {activeToolCall && (
            <div className="animate-fade-in-up">
              <ToolCallIndicator toolCall={activeToolCall} />
            </div>
          )}
        </div>

        <div ref={bottomRef} />
      </div>
    </div>
  );
}
