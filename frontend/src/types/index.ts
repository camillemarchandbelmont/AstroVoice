/**
 * Shared types for AstroVoice frontend.
 */

/** A single chat message in the conversation. */
export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  timestamp: number;
  /** Attached tool result data (e.g., tarot spread JSON from draw_cards). */
  toolData?: Record<string, unknown>;
}

/** Current status of the agent. */
export type AgentStatus =
  | "idle"
  | "connecting"
  | "streaming"
  | "tool_calling"
  | "finished"
  | "error";

/** Information about an active tool call. */
export interface ActiveToolCall {
  toolCallId: string;
  toolName: string;
}

export type VoiceStatus =
  | "idle"
  | "connecting"
  | "listening"
  | "speaking"
  | "tool_calling"
  | "error";

export interface Transcript {
  role: "user" | "assistant";
  text: string;
  isFinal: boolean;
}
