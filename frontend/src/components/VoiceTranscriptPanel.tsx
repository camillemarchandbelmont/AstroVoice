/**
 * VoiceTranscriptPanel — Left panel showing ASTRA's conversation during voice mode.
 *
 * Features:
 * - Scrollable transcript history with status indicator
 * - i18n labels (fr/en/es)
 * - Session rotation countdown (shows warning in last 30s)
 */

import { useEffect, useRef } from "react";
import VoiceButton from "./VoiceButton";
import type { Transcript, VoiceStatus, AppLanguage } from "../types";
import { t } from "../lib/language";

interface VoiceTranscriptPanelProps {
  status: VoiceStatus;
  transcript: Transcript | null;
  transcripts: Transcript[];
  sessionTimeLeft: number | null;
  language: AppLanguage;
  onStop: () => void;
}

const STATUS_DOT: Partial<Record<VoiceStatus, string>> = {
  connecting: "bg-purple-400 animate-pulse",
  listening: "bg-green-500 voice-pulse",
  speaking: "bg-amber-400 voice-pulse",
  tool_calling: "bg-indigo-400 animate-pulse",
  rotating: "bg-yellow-400 animate-pulse",
};

export default function VoiceTranscriptPanel({
  status,
  transcript,
  transcripts,
  sessionTimeLeft,
  language,
  onStop,
}: VoiceTranscriptPanelProps) {
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [transcripts, transcript]);

  /** Format seconds as M:SS */
  const formatTime = (seconds: number) => {
    const m = Math.floor(seconds / 60);
    const s = seconds % 60;
    return `${m}:${s.toString().padStart(2, "0")}`;
  };

  const statusLabel =
    status === "connecting" ? t(language, "connecting")
    : status === "listening" ? t(language, "listening")
    : status === "speaking" ? t(language, "speaking")
    : status === "tool_calling" ? t(language, "toolCalling")
    : status === "rotating" ? t(language, "sessionRotating")
    : t(language, "ready");

  // Show countdown warning in last 30 seconds
  const showCountdownWarning =
    sessionTimeLeft !== null && sessionTimeLeft <= 30 && sessionTimeLeft > 0;

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div className="flex items-center justify-between px-5 py-4 border-b border-gray-800/50">
        <div className="flex items-center gap-3">
          <div className="text-xl">✨</div>
          <div>
            <h2 className="text-sm font-semibold text-purple-300">ASTRA</h2>
            <div className="flex items-center gap-1.5 mt-0.5">
              <div className={`h-1.5 w-1.5 rounded-full ${STATUS_DOT[status] || "bg-gray-500"}`} />
              <span className="text-[10px] text-gray-500">{statusLabel}</span>
            </div>
          </div>
        </div>

        <div className="flex items-center gap-3">
          {/* Session timer */}
          {sessionTimeLeft !== null && (
            <span
              className={`text-[10px] font-mono tabular-nums ${
                showCountdownWarning ? "text-amber-400 animate-pulse" : "text-gray-600"
              }`}
              title="Temps restant avant rotation de session"
            >
              {formatTime(sessionTimeLeft)}
            </span>
          )}
          <VoiceButton status={status} onStart={() => {}} onStop={onStop} />
        </div>
      </div>

      {/* Rotation warning banner */}
      {showCountdownWarning && (
        <div className="bg-amber-500/10 border-b border-amber-500/20 px-5 py-2 text-[11px] text-amber-300/80 text-center">
          {language === "fr" && "⟳ Reconnexion automatique dans quelques secondes..."}
          {language === "en" && "⟳ Auto-reconnecting in a few seconds..."}
          {language === "es" && "⟳ Reconexión automática en unos segundos..."}
        </div>
      )}

      {/* Transcript area */}
      <div className="flex-1 overflow-y-auto px-5 py-4 space-y-3">
        {transcripts.length === 0 && !transcript && (
          <div className="text-center py-12">
            <div className="text-4xl mb-3 opacity-40">🎙️</div>
            <p className="text-gray-500 text-sm">
              {language === "fr" && "Parlez, ASTRA vous écoute..."}
              {language === "en" && "Speak, ASTRA is listening..."}
              {language === "es" && "Hable, ASTRA le escucha..."}
            </p>
          </div>
        )}

        {transcripts.map((t, i) => (
          <div
            key={i}
            className={`flex ${t.role === "user" ? "justify-end" : "justify-start"}`}
          >
            <div
              className={`max-w-[85%] rounded-2xl px-4 py-2.5 text-sm leading-relaxed ${
                t.role === "user"
                  ? "bg-indigo-600/30 text-indigo-100 rounded-br-md"
                  : "bg-gray-800/60 text-gray-200 rounded-bl-md border border-gray-700/30"
              }`}
            >
              <span className="text-[9px] font-medium uppercase tracking-wider opacity-40 block mb-0.5">
                {t.role === "user"
                  ? language === "fr" ? "Vous" : language === "es" ? "Usted" : "You"
                  : "ASTRA"}
              </span>
              {t.text}
            </div>
          </div>
        ))}

        {/* Live (non-final) transcript */}
        {transcript && !transcript.isFinal && (
          <div className={`flex ${transcript.role === "user" ? "justify-end" : "justify-start"}`}>
            <div
              className={`max-w-[85%] rounded-2xl px-4 py-2.5 text-sm leading-relaxed opacity-60 italic ${
                transcript.role === "user"
                  ? "bg-indigo-600/20 text-indigo-200 rounded-br-md"
                  : "bg-gray-800/40 text-gray-300 rounded-bl-md"
              }`}
            >
              {transcript.text}
            </div>
          </div>
        )}

        <div ref={bottomRef} />
      </div>
    </div>
  );
}
