/**
 * ChatInput — Text input with auto-grow textarea and send button.
 *
 * Features:
 * - Auto-growing textarea (CSS field-sizing: content)
 * - Enter to send, Shift+Enter for new line
 * - Send button with arrow icon
 * - Disabled state during agent processing
 * - i18n labels (fr/en/es)
 */

import { useState, useCallback, useRef, type KeyboardEvent } from "react";
import VoiceButton from "./VoiceButton";
import type { VoiceStatus, AppLanguage } from "../types";
import { t } from "../lib/language";

interface ChatInputProps {
  onSend: (message: string) => void;
  disabled: boolean;
  voiceStatus: VoiceStatus;
  onVoiceStart: () => void;
  onVoiceStop: () => void;
  language?: AppLanguage;
}

export default function ChatInput({ onSend, disabled, voiceStatus, onVoiceStart, onVoiceStop, language = "fr" }: ChatInputProps) {
  const [input, setInput] = useState("");
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const handleSend = useCallback(() => {
    const trimmed = input.trim();
    if (!trimmed || disabled) return;
    onSend(trimmed);
    setInput("");
    // Re-focus textarea after send
    setTimeout(() => textareaRef.current?.focus(), 0);
  }, [input, disabled, onSend]);

  const handleKeyDown = useCallback(
    (e: KeyboardEvent<HTMLTextAreaElement>) => {
      if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        handleSend();
      }
    },
    [handleSend]
  );

  const canSend = input.trim().length > 0 && !disabled;

  return (
    <div className="border-t border-gray-800 bg-gray-900/95 backdrop-blur-sm p-4">
      <div className="flex gap-3 max-w-3xl mx-auto items-end">
        <VoiceButton status={voiceStatus} onStart={onVoiceStart} onStop={onVoiceStop} />
        <textarea
          ref={textareaRef}
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          disabled={disabled}
          placeholder={t(language, "placeholder")}
          rows={1}
          className="flex-1 resize-none rounded-xl bg-gray-800 border border-gray-700 px-4 py-3 text-sm text-gray-100 placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-purple-500/40 focus:border-purple-500/40 disabled:opacity-50 transition-all duration-200"
        />
        <button
          onClick={handleSend}
          disabled={!canSend}
          aria-label={t(language, "send")}
          className="flex-shrink-0 rounded-xl bg-purple-600 hover:bg-purple-500 disabled:bg-gray-700 disabled:text-gray-500 h-[44px] w-[44px] flex items-center justify-center text-white transition-all duration-200 shadow-lg shadow-purple-500/20 disabled:shadow-none"
        >
          <svg
            xmlns="http://www.w3.org/2000/svg"
            viewBox="0 0 24 24"
            fill="currentColor"
            className="w-5 h-5"
          >
            <path d="M3.478 2.405a.75.75 0 00-.926.94l2.432 7.905H13.5a.75.75 0 010 1.5H4.984l-2.432 7.905a.75.75 0 00.926.94 60.519 60.519 0 0018.445-8.986.75.75 0 000-1.218A60.517 60.517 0 003.478 2.405z" />
          </svg>
        </button>
      </div>
      <p className="text-center text-[10px] text-gray-600 mt-2 max-w-3xl mx-auto">
        {t(language, "hint")}
      </p>
    </div>
  );
}
