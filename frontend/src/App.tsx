/**
 * App — Root component for AstroVoice chat interface.
 *
 * Switches between text chat mode and split-screen voice mode.
 * Detects user language from navigator.language (fr/en/es).
 */

import { useAstroAgent } from "./hooks/useAstroAgent";
import { useVoiceAgent } from "./hooks/useVoiceAgent";
import SessionHeader from "./components/SessionHeader";
import ChatWindow from "./components/ChatWindow";
import ChatInput from "./components/ChatInput";
import VoiceLayout from "./components/VoiceLayout";

export default function App() {
  const { messages, status, activeToolCall, sendMessage, resetSession } =
    useAstroAgent();
  const voice = useVoiceAgent();

  const isDisabled =
    status === "connecting" || status === "streaming" || status === "tool_calling";

  const voiceActive =
    voice.status !== "idle" &&
    voice.status !== "error";

  return (
    <div className="h-screen flex flex-col bg-gray-950 text-gray-100">
      <SessionHeader status={voiceActive ? "streaming" : status} onReset={resetSession} />

      {voiceActive ? (
        <VoiceLayout
          status={voice.status}
          transcript={voice.transcript}
          transcripts={voice.transcripts}
          voiceMessages={voice.voiceMessages}
          activeToolCall={voice.activeToolCall}
          sessionTimeLeft={voice.sessionTimeLeft}
          language={voice.language}
          onStop={voice.stopVoice}
        />
      ) : (
        <>
          <ChatWindow
            messages={messages}
            activeToolCall={activeToolCall}
            status={status}
            onSendSuggestion={sendMessage}
            language={voice.language}
          />
          <ChatInput
            onSend={sendMessage}
            disabled={isDisabled}
            voiceStatus={voice.status}
            onVoiceStart={voice.startVoice}
            onVoiceStop={voice.stopVoice}
            language={voice.language}
          />
        </>
      )}
    </div>
  );
}
