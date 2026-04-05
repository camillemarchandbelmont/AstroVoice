/**
 * App — Root component for AstroVoice chat interface.
 *
 * Dark astro/mystique theme with responsive layout.
 */

import { useAstroAgent } from "./hooks/useAstroAgent";
import { useVoiceAgent } from "./hooks/useVoiceAgent";
import SessionHeader from "./components/SessionHeader";
import ChatWindow from "./components/ChatWindow";
import ChatInput from "./components/ChatInput";
import TranscriptOverlay from "./components/TranscriptOverlay";

export default function App() {
  const { messages, status, activeToolCall, sendMessage, resetSession } =
    useAstroAgent();
  const voice = useVoiceAgent();

  const isDisabled =
    status === "connecting" || status === "streaming" || status === "tool_calling";

  const effectiveToolCall = voice.status !== "idle" ? voice.activeToolCall : activeToolCall;

  // Merge text chat messages with voice tool results (tarot cards, charts, etc.)
  const allMessages = [...messages, ...voice.voiceMessages];

  return (
    <div className="h-screen flex flex-col bg-gray-950 text-gray-100">
      <SessionHeader status={status} onReset={resetSession} />
      <ChatWindow
        messages={allMessages}
        activeToolCall={effectiveToolCall}
        status={status}
        onSendSuggestion={sendMessage}
      />
      <TranscriptOverlay status={voice.status} transcript={voice.transcript} transcripts={voice.transcripts} />
      <ChatInput
        onSend={sendMessage}
        disabled={isDisabled}
        voiceStatus={voice.status}
        onVoiceStart={voice.startVoice}
        onVoiceStop={voice.stopVoice}
      />
    </div>
  );
}
