/**
 * VoiceButton — Mic toggle with animated visual feedback.
 */

import type { VoiceStatus } from "../types";

interface VoiceButtonProps {
  status: VoiceStatus;
  onStart: () => void;
  onStop: () => void;
}

const STATUS_RING: Record<VoiceStatus, string> = {
  idle: "border-gray-600",
  connecting: "border-purple-500 animate-pulse",
  listening: "border-green-500 voice-pulse",
  speaking: "border-amber-400 voice-pulse",
  tool_calling: "border-indigo-400 animate-pulse",
  error: "border-red-500",
};

export default function VoiceButton({ status, onStart, onStop }: VoiceButtonProps) {
  const active = status !== "idle" && status !== "error";

  return (
    <button
      onClick={active ? onStop : onStart}
      className={`relative h-12 w-12 rounded-full border-2 transition-all duration-300 flex items-center justify-center
        ${STATUS_RING[status]}
        ${active ? "bg-red-900/30 hover:bg-red-900/50" : "bg-gray-800 hover:bg-gray-700"}
      `}
      title={active ? "Arrêter la voix" : "Parler à ASTRA"}
    >
      {active ? (
        <svg className="w-5 h-5 text-red-400" fill="currentColor" viewBox="0 0 24 24">
          <rect x="6" y="6" width="12" height="12" rx="2" />
        </svg>
      ) : (
        <svg className="w-5 h-5 text-gray-300" fill="currentColor" viewBox="0 0 24 24">
          <path d="M12 1a4 4 0 0 0-4 4v6a4 4 0 0 0 8 0V5a4 4 0 0 0-4-4zm0 16a6 6 0 0 0 6-6h-2a4 4 0 1 1-8 0H6a6 6 0 0 0 6 6zm-1 2v2h2v-2h-2z" />
        </svg>
      )}
    </button>
  );
}
