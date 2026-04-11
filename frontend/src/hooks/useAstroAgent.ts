/**
 * useAstroAgent — Custom React hook for AG-UI communication.
 *
 * Connects to the ag-ui-strands backend via SSE (Server-Sent Events),
 * consuming AG-UI protocol events and managing chat state.
 *
 * This hook replaces what @ag-ui/react would provide if it existed as a package.
 * It uses @ag-ui/client types for event definitions.
 */

import { useState, useCallback, useRef } from "react";
import { v4 as uuidv4 } from "uuid";
import { AGENT_URL } from "../lib/agui-client";
import type { ChatMessage, AgentStatus, ActiveToolCall } from "../types";

/** Return type of the useAstroAgent hook. */
export interface UseAstroAgentReturn {
  messages: ChatMessage[];
  status: AgentStatus;
  activeToolCall: ActiveToolCall | null;
  sendMessage: (content: string) => void;
  resetSession: () => void;
  threadId: string;
}

export function useAstroAgent(): UseAstroAgentReturn {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [status, setStatus] = useState<AgentStatus>("idle");
  const [activeToolCall, setActiveToolCall] = useState<ActiveToolCall | null>(
    null
  );
  const threadIdRef = useRef<string>(uuidv4());
  const abortRef = useRef<AbortController | null>(null);

  // Ref to always have current messages without stale closures
  const messagesRef = useRef<ChatMessage[]>(messages);
  messagesRef.current = messages;

  const sendMessage = useCallback(
    async (content: string) => {
      // Add user message to state
      const userMessage: ChatMessage = {
        id: uuidv4(),
        role: "user",
        content,
        timestamp: Date.now(),
      };
      setMessages((prev) => [...prev, userMessage]);
      setStatus("connecting");

      // Abort any previous request
      if (abortRef.current) {
        abortRef.current.abort();
      }
      abortRef.current = new AbortController();

      // Prepare AG-UI RunAgentInput payload (camelCase per AG-UI protocol)
      const runId = uuidv4();
      const allMessages = [...messagesRef.current, userMessage];
      const payload = {
        threadId: threadIdRef.current,
        runId: runId,
        state: {},
        messages: allMessages.map((msg) => ({
          id: msg.id,
          role: msg.role,
          content: msg.content,
        })),
        tools: [],
        context: [],
        forwardedProps: {},
      };

      // Track the current assistant message ID — updated on each TEXT_MESSAGE_START
      let currentAssistantId = "";
      let currentContent = "";
      // Track tool call data for rich rendering (e.g., tarot spreads)
      let pendingToolName = "";
      let pendingToolArgs = "";
      let pendingToolData: Record<string, unknown> | null = null;
      // Map toolCallId → toolName so we can identify results (results arrive after TOOL_CALL_END)
      const toolCallNames: Record<string, string> = {};

      try {
        const response = await fetch(AGENT_URL, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Accept: "text/event-stream",
          },
          body: JSON.stringify(payload),
          signal: abortRef.current.signal,
        });

        if (!response.ok) {
          throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }

        const reader = response.body?.getReader();
        if (!reader) {
          throw new Error("No response body");
        }

        const decoder = new TextDecoder();
        let buffer = "";

        while (true) {
          const { done, value } = await reader.read();
          if (done) break;

          buffer += decoder.decode(value, { stream: true });

          // Parse SSE events from buffer
          const lines = buffer.split("\n");
          buffer = lines.pop() || ""; // Keep incomplete line in buffer

          for (const line of lines) {
            if (!line.startsWith("data: ")) continue;

            const data = line.slice(6).trim();
            if (!data || data === "[DONE]") continue;

            try {
              const event = JSON.parse(data);
              const type = event.type as string;

              switch (type) {
                case "RUN_STARTED":
                  setStatus("streaming");
                  break;

                case "TEXT_MESSAGE_START": {
                  // ag-ui-strands sends a TEXT_MESSAGE_START for each text segment
                  // (before tool call, after tool call, etc.)
                  // Use the event's messageId to uniquely identify each message.
                  const msgId =
                    (event.messageId as string) || uuidv4();

                  // Check if we should append to existing assistant message or create new one
                  // If we already have a message accumulating, finalize it first
                  if (currentAssistantId && currentContent) {
                    // Previous message segment is done, keep it as-is
                  }

                  currentAssistantId = msgId;
                  currentContent = "";

                  // Attach pending tool data (e.g., tarot) to this message
                  const toolDataForMsg = pendingToolData;
                  if (pendingToolData) pendingToolData = null;

                  setMessages((prev) => {
                    // Don't add if a message with this ID already exists
                    if (prev.some((m) => m.id === msgId)) return prev;
                    return [
                      ...prev,
                      {
                        id: msgId,
                        role: "assistant",
                        content: "",
                        timestamp: Date.now(),
                        ...(toolDataForMsg ? { toolData: toolDataForMsg } : {}),
                      },
                    ];
                  });
                  setStatus("streaming");
                  break;
                }

                case "TEXT_MESSAGE_CONTENT": {
                  const delta = (event.delta as string) || "";
                  currentContent += delta;
                  const updatedContent = currentContent;
                  const targetId = currentAssistantId;
                  setMessages((prev) =>
                    prev.map((msg) =>
                      msg.id === targetId
                        ? { ...msg, content: updatedContent }
                        : msg
                    )
                  );
                  break;
                }

                case "TEXT_MESSAGE_END":
                  // Message segment complete — keep currentAssistantId for reference
                  break;

                case "TOOL_CALL_START": {
                  const callId = (event.toolCallId as string) || "";
                  pendingToolName = (event.toolCallName as string) || "";
                  pendingToolArgs = "";
                  toolCallNames[callId] = pendingToolName;
                  setStatus("tool_calling");
                  setActiveToolCall({
                    toolCallId: callId,
                    toolName: pendingToolName,
                  });
                  break;
                }

                case "TOOL_CALL_ARGS": {
                  const argsDelta = (event.delta as string) || "";
                  pendingToolArgs += argsDelta;
                  break;
                }

                case "TOOL_CALL_END":
                  // Don't clear pendingToolName here — we need it when TOOL_CALL_RESULT arrives
                  setActiveToolCall(null);
                  setStatus("streaming");
                  break;

                case "TOOL_CALL_RESULT": {
                  // Capture tool results for rich visual rendering
                  const resultToolId = (event.toolCallId as string) || "";
                  const toolName = pendingToolName || toolCallNames[resultToolId] || "";
                  const visualTools = [
                    "draw_cards", "get_natal_chart", "get_horoscope",
                    "get_transits", "get_weekly_transits",
                    "get_compatibility",
                  ];

                  if (visualTools.includes(toolName)) {
                    try {
                      const resultStr = (event.content as string) || "";
                      const parsed = JSON.parse(resultStr);
                      if (!parsed.error) {
                        pendingToolData = parsed;
                      }
                    } catch {
                      // Not valid JSON, skip
                    }
                  }
                  break;
                }

                case "RUN_FINISHED":
                  setStatus("finished");
                  setActiveToolCall(null);
                  break;

                case "RUN_ERROR":
                  console.error(
                    "Agent error:",
                    event.message || event.error
                  );
                  setStatus("error");
                  break;

                default:
                  // Unknown event type — ignore
                  break;
              }
            } catch {
              // Skip non-JSON lines
            }
          }
        }

        setStatus("finished");
        // Brief delay then back to idle
        setTimeout(() => setStatus("idle"), 500);
      } catch (err: unknown) {
        if (err instanceof Error && err.name === "AbortError") return;
        console.error("AG-UI stream error:", err);
        setStatus("error");
        setTimeout(() => setStatus("idle"), 2000);
      }
    },
    []
  );

  const resetSession = useCallback(() => {
    if (abortRef.current) {
      abortRef.current.abort();
    }
    setMessages([]);
    setStatus("idle");
    setActiveToolCall(null);
    threadIdRef.current = uuidv4();
  }, []);

  return {
    messages,
    status,
    activeToolCall,
    sendMessage,
    resetSession,
    threadId: threadIdRef.current,
  };
}
