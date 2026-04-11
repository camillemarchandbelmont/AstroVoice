/**
 * VoiceTranscriptPanel — Left panel showing ASTRA's conversation during voice mode.
 *
 * Scrollable transcript history with status indicator and voice controls.
 */

import { useEffect, useRef } from "react";
import VoiceButton from "./VoiceButton";
import type { Transcript, VoiceStatus } from "../types";

interface VoiceTranscriptPanelProps {
  status: VoiceStatus;
  transcript: Transcript | null;
  transcripts: Transcript[];
  onStop: () => void;
}

const STATUS_LABEL: Partial<Record<VoiceStatus, string>> = {
  connecting: "Connexion en cours...",
  listening: "ASTRA vous écoute...",
  speaking: "ASTRA parle...",
  tool_calling: "Consultation en cours...",
};

const STATUS_DOT: Partial<Record<VoiceStatus, string>> = {
  connecting: "bg-purple-400 animate-pulse",
  listening: "bg-green-500 voice-pulse",
  speaking: "bg-amber-400 voice-pulse",
  tool_calling: "bg-indigo-400 animate-pulse",
};

export default function VoiceTranscriptPanel({
  status,
  transcript,
  transcripts,
  onStop,
}: VoiceTranscriptPanelProps) {
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [transcripts, transcript]);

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
              <span className="text-[10px] text-gray-500">
                {STATUS_LABEL[status] || "Voix active"}
              </span>
            </div>
          </div>
        </div>
        <VoiceButton status={status} onStart={() => {}} onStop={onStop} />
      </div>

      {/* Transcript area */}
      <div className="flex-1 overflow-y-auto px-5 py-4 space-y-3">
        {transcripts.length === 0 && !transcript && (
          <div className="text-center py-12">
            <div className="text-4xl mb-3 opacity-40">🎙️</div>
            <p className="text-gray-500 text-sm">Parlez, ASTRA vous écoute...</p>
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
                {t.role === "user" ? "Vous" : "ASTRA"}
              </span>
              {t.text}
            </div>
          </div>
        ))}

        <div ref={bottomRef} />
      </div>
    </div>
  );
}
