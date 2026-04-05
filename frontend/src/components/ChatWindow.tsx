/**
 * ChatWindow — Main chat area displaying messages with auto-scroll.
 *
 * Features:
 * - Welcome screen with clickable suggestion chips
 * - Auto-scroll on new content
 * - Typing indicator during connection
 * - Tool call indicator during tool execution
 * - Fade-in animation for new messages
 */

import { useEffect, useRef } from "react";
import MessageBubble from "./MessageBubble";
import ToolCallIndicator from "./ToolCallIndicator";
import type { ChatMessage, ActiveToolCall, AgentStatus } from "../types";

interface ChatWindowProps {
  messages: ChatMessage[];
  activeToolCall: ActiveToolCall | null;
  status: AgentStatus;
  onSendSuggestion?: (text: string) => void;
}

const SUGGESTIONS = [
  { emoji: "🌟", text: "Calcule mon thème natal" },
  { emoji: "🃏", text: "Tire-moi les cartes" },
  { emoji: "♈", text: "Mon horoscope de la semaine" },
  { emoji: "💕", text: "Tirage amour" },
  { emoji: "💼", text: "Guidance carrière" },
  { emoji: "🔮", text: "Que me réserve l'avenir ?" },
];

export default function ChatWindow({
  messages,
  activeToolCall,
  status,
  onSendSuggestion,
}: ChatWindowProps) {
  const bottomRef = useRef<HTMLDivElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom on new messages or tool calls
  useEffect(() => {
    if (bottomRef.current) {
      bottomRef.current.scrollIntoView({ behavior: "smooth" });
    }
  }, [messages, activeToolCall, status]);

  const handleSuggestionClick = (text: string) => {
    if (onSendSuggestion && status === "idle") {
      onSendSuggestion(text);
    }
  };

  return (
    <div ref={containerRef} className="flex-1 overflow-y-auto px-4 py-6">
      <div className="max-w-3xl mx-auto">
        {/* Welcome screen when no messages */}
        {messages.length === 0 && (
          <div className="text-center py-16 animate-fade-in-up">
            {/* Logo / Icon */}
            <div className="text-7xl mb-6 drop-shadow-lg">✨🔮</div>

            <h2 className="text-3xl font-bold bg-gradient-to-r from-purple-400 via-violet-400 to-indigo-400 bg-clip-text text-transparent mb-3">
              Bienvenue chez ASTRA
            </h2>

            <p className="text-gray-400 max-w-lg mx-auto text-sm leading-relaxed mb-2">
              Je suis votre guide en <strong className="text-purple-300">astrologie</strong> et{" "}
              <strong className="text-purple-300">tarot</strong>.
              Posez-moi une question ou choisissez une consultation ci-dessous.
            </p>

            <p className="text-gray-500 text-xs mb-8">
              Consultations en français · Tirages sécurisés · Interprétations personnalisées
            </p>

            {/* Clickable suggestion chips */}
            <div className="flex flex-wrap justify-center gap-2 max-w-md mx-auto">
              {SUGGESTIONS.map(({ emoji, text }) => (
                <button
                  key={text}
                  onClick={() => handleSuggestionClick(text)}
                  disabled={status !== "idle"}
                  className="text-xs px-3 py-2 rounded-full bg-gray-800/80 border border-gray-700 text-gray-300 hover:border-purple-500/50 hover:text-purple-300 hover:bg-gray-800 transition-all duration-200 cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {emoji} {text}
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Messages */}
        {messages.map((msg) => (
          <div key={msg.id} className="animate-fade-in-up">
            <MessageBubble message={msg} />
          </div>
        ))}

        {/* Tool call indicator */}
        {activeToolCall && (
          <div className="animate-fade-in-up">
            <ToolCallIndicator toolCall={activeToolCall} />
          </div>
        )}

        {/* Typing indicator when connecting */}
        {status === "connecting" && (
          <div className="flex justify-start mb-4 animate-fade-in-up">
            <div className="bg-gray-800 rounded-2xl px-4 py-3 rounded-bl-md border border-gray-700">
              <div className="flex gap-1.5">
                <div className="h-2 w-2 rounded-full bg-purple-400 typing-dot"></div>
                <div className="h-2 w-2 rounded-full bg-purple-400 typing-dot"></div>
                <div className="h-2 w-2 rounded-full bg-purple-400 typing-dot"></div>
              </div>
            </div>
          </div>
        )}

        {/* Error indicator */}
        {status === "error" && (
          <div className="flex justify-start mb-4 animate-fade-in-up">
            <div className="bg-red-900/20 border border-red-500/30 rounded-2xl px-4 py-3 text-sm text-red-300">
              ⚠️ Une erreur est survenue. Veuillez réessayer.
            </div>
          </div>
        )}

        <div ref={bottomRef} />
      </div>
    </div>
  );
}
