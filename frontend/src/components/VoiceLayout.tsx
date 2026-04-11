/**
 * VoiceLayout — Split-screen layout for voice mode.
 *
 * Left panel: ASTRA transcript conversation.
 * Right panel: Visual tool results (tarot, charts, etc.).
 */

import VoiceTranscriptPanel from "./VoiceTranscriptPanel";
import VoiceAssetsPanel from "./VoiceAssetsPanel";
import type { Transcript, VoiceStatus, ChatMessage, ActiveToolCall } from "../types";

interface VoiceLayoutProps {
  status: VoiceStatus;
  transcript: Transcript | null;
  transcripts: Transcript[];
  voiceMessages: ChatMessage[];
  activeToolCall: ActiveToolCall | null;
  onStop: () => void;
}

export default function VoiceLayout({
  status,
  transcript,
  transcripts,
  voiceMessages,
  activeToolCall,
  onStop,
}: VoiceLayoutProps) {
  return (
    <div className="flex-1 flex overflow-hidden">
      {/* Left — Transcript */}
      <div className="w-1/2 border-r border-gray-800/50 bg-gray-950">
        <VoiceTranscriptPanel
          status={status}
          transcript={transcript}
          transcripts={transcripts}
          onStop={onStop}
        />
      </div>

      {/* Right — Visual assets */}
      <div className="w-1/2 bg-gray-900/50">
        <VoiceAssetsPanel
          messages={voiceMessages}
          activeToolCall={activeToolCall}
        />
      </div>
    </div>
  );
}
