/**
 * App — Root component for AstroVoice chat interface.
 *
 * Dark astro/mystique theme with responsive layout.
 */

import { useAstroAgent } from "./hooks/useAstroAgent";
import SessionHeader from "./components/SessionHeader";
import ChatWindow from "./components/ChatWindow";
import ChatInput from "./components/ChatInput";

export default function App() {
  const { messages, status, activeToolCall, sendMessage, resetSession } =
    useAstroAgent();

  const isDisabled =
    status === "connecting" || status === "streaming" || status === "tool_calling";

  return (
    <div className="h-screen flex flex-col bg-gray-950 text-gray-100">
      <SessionHeader status={status} onReset={resetSession} />
      <ChatWindow
        messages={messages}
        activeToolCall={activeToolCall}
        status={status}
        onSendSuggestion={sendMessage}
      />
      <ChatInput onSend={sendMessage} disabled={isDisabled} />
    </div>
  );
}
