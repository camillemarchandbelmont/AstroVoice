/**
 * TranscriptOverlay — Shows real-time speech-to-text transcript with scrollable history.
 */

import { useEffect, useRef } from "react";
import type { Transcript, VoiceStatus } from "../types";

interface TranscriptOverlayProps {
  status: VoiceStatus;
  transcript: Transcript | null;
  transcripts: Transcript[];
}

export default function TranscriptOverlay({ status, transcript, transcripts }: TranscriptOverlayProps) {
  if (status === "idle") return null;

  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [transcripts, transcript]);

  return (
    <div className="fixed bottom-28 left-1/2 -translate-x-1/2 max-w-lg w-full px-4 z-50">
      <div className="rounded-2xl bg-gray-900/90 backdrop-blur-sm border border-gray-700/50 px-5 py-3 shadow-2xl">
        {/* Status indicator */}
        <div className="flex items-center gap-2 mb-2">
          <div className={`h-2 w-2 rounded-full ${
            status === "listening" ? "bg-green-500 voice-pulse" :
            status === "speaking" ? "bg-amber-400 voice-pulse" :
            status === "tool_calling" ? "bg-indigo-400 animate-pulse" :
            status === "connecting" ? "bg-purple-400 animate-pulse" :
            "bg-gray-500"
          }`} />
          <span className="text-[11px] text-gray-400">
            {status === "listening" && "ASTRA vous écoute..."}
            {status === "speaking" && "ASTRA parle..."}
            {status === "tool_calling" && "ASTRA consulte ses outils..."}
            {status === "connecting" && "Connexion..."}
          </span>
        </div>

        {/* Transcript history */}
        <div className="max-h-32 overflow-y-auto space-y-1.5">
          {transcripts.map((t, i) => (
            <p key={i} className={`text-sm leading-relaxed ${
              t.role === "user" ? "text-gray-400" : "text-purple-300/80"
            }`}>
              <span className="text-[10px] font-medium mr-1.5 uppercase tracking-wider opacity-50">
                {t.role === "user" ? "Vous" : "ASTRA"}
              </span>
              {t.text}
            </p>
          ))}

          {/* Live (non-final) transcript */}
          {transcript && !transcript.isFinal && (
            <p className={`text-sm leading-relaxed opacity-50 ${
              transcript.role === "user" ? "text-gray-300" : "text-purple-200"
            }`}>
              <span className="text-[10px] font-medium mr-1.5 uppercase tracking-wider opacity-50">
                {transcript.role === "user" ? "Vous" : "ASTRA"}
              </span>
              {transcript.text}
            </p>
          )}
          <div ref={bottomRef} />
        </div>
      </div>
    </div>
  );
}
