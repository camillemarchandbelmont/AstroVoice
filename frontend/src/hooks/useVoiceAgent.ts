/**
 * useVoiceAgent — Real-time voice conversations via WebSocket + Nova Sonic.
 *
 * Features:
 * - Language detection from navigator.language (fr/en/es)
 * - 7-minute session rotation timer (Nova Sonic 8-min limit)
 * - Barge-in: user speech interrupts agent response
 * - Visual tool results forwarded for display
 */

import { useState, useRef, useCallback, useEffect } from "react";
import { v4 as uuidv4 } from "uuid";
import { AudioCapture } from "../audio/capture";
import { AudioPlayback } from "../audio/playback";
import { detectLanguage } from "../lib/language";
import type { VoiceStatus, Transcript, ActiveToolCall, ChatMessage, AppLanguage } from "../types";

export interface UseVoiceAgentReturn {
  status: VoiceStatus;
  transcript: Transcript | null;
  transcripts: Transcript[];
  activeToolCall: ActiveToolCall | null;
  voiceMessages: ChatMessage[];
  language: AppLanguage;
  sessionTimeLeft: number | null; // seconds remaining, null when not active
  startVoice: () => void;
  stopVoice: () => void;
}

const WS_URL = `${window.location.protocol === "https:" ? "wss:" : "ws:"}//${window.location.host}/ws`;

/** Nova Sonic hard limit is 8 minutes — we rotate at 7 minutes (420 seconds). */
const ROTATION_THRESHOLD_MS = 7 * 60 * 1000; // 7 minutes

export function useVoiceAgent(): UseVoiceAgentReturn {
  const [status, setStatus] = useState<VoiceStatus>("idle");
  const [transcript, setTranscript] = useState<Transcript | null>(null);
  const [transcripts, setTranscripts] = useState<Transcript[]>([]);
  const [activeToolCall, setActiveToolCall] = useState<ActiveToolCall | null>(null);
  const [voiceMessages, setVoiceMessages] = useState<ChatMessage[]>([]);
  const [sessionTimeLeft, setSessionTimeLeft] = useState<number | null>(null);
  const [language] = useState<AppLanguage>(detectLanguage);

  const wsRef = useRef<WebSocket | null>(null);
  const captureRef = useRef<AudioCapture>(new AudioCapture());
  const playbackRef = useRef<AudioPlayback>(new AudioPlayback());

  // Rotation timer refs
  const rotationTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const countdownIntervalRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const sessionStartRef = useRef<number>(0);

  // Pending rotation state: keep transcripts and voice messages across rotation
  const transcriptsRef = useRef<Transcript[]>([]);
  const voiceMessagesRef = useRef<ChatMessage[]>([]);

  /** Start the 7-minute countdown for session rotation. */
  const startRotationTimer = useCallback((ws: WebSocket) => {
    sessionStartRef.current = Date.now();

    // Countdown interval (update every second)
    countdownIntervalRef.current = setInterval(() => {
      const elapsed = Date.now() - sessionStartRef.current;
      const remaining = Math.max(0, Math.ceil((ROTATION_THRESHOLD_MS - elapsed) / 1000));
      setSessionTimeLeft(remaining);
    }, 1000);

    // Rotation trigger at 7 minutes
    rotationTimerRef.current = setTimeout(() => {
      console.info("[Voice] Session rotation triggered at 7 minutes");
      performRotation(ws);
    }, ROTATION_THRESHOLD_MS);
  }, []);

  /** Clear rotation timers. */
  const clearRotationTimers = useCallback(() => {
    if (rotationTimerRef.current) {
      clearTimeout(rotationTimerRef.current);
      rotationTimerRef.current = null;
    }
    if (countdownIntervalRef.current) {
      clearInterval(countdownIntervalRef.current);
      countdownIntervalRef.current = null;
    }
    setSessionTimeLeft(null);
  }, []);

  /**
   * Perform transparent session rotation:
   * 1. Stop current audio capture/playback
   * 2. Send "stop" to close BidiAgent gracefully
   * 3. Open a new WebSocket with continuation context
   */
  const performRotation = useCallback((oldWs: WebSocket) => {
    setStatus("connecting");

    // Save current context
    const savedTranscripts = [...transcriptsRef.current];
    const savedMessages = [...voiceMessagesRef.current];

    // Stop capture/playback but keep state
    captureRef.current.stop();
    playbackRef.current.stop();

    // Close old WS gracefully (don't trigger full cleanup)
    if (oldWs.readyState === WebSocket.OPEN) {
      oldWs.send(JSON.stringify({ type: "stop" }));
    }
    oldWs.close();
    wsRef.current = null;

    // Brief pause for graceful close, then reconnect
    setTimeout(() => {
      const ws = new WebSocket(WS_URL);
      wsRef.current = ws;

      ws.onopen = () => {
        ws.send(JSON.stringify({
          type: "start",
          language,
          rotation: true,
          previous_transcripts: savedTranscripts.slice(-5).map((t) => t.text).join(" "),
        }));
      };

      ws.onmessage = handleMessage(ws);
      ws.onerror = () => { setStatus("error"); cleanup(); };
      ws.onclose = () => { if (status !== "idle") cleanup(); };

      // Restore context
      setTranscripts(savedTranscripts);
      setVoiceMessages(savedMessages);

      // Restart rotation timer for new session
      startRotationTimer(ws);
    }, 500);
  }, [language, startRotationTimer]);

  /** Build the WebSocket message handler (shared between initial and rotated sessions). */
  const handleMessage = useCallback(
    (ws: WebSocket) => (e: MessageEvent) => {
      const msg = JSON.parse(e.data as string);

      switch (msg.type) {
        case "started":
          setStatus("listening");
          playbackRef.current.start();
          captureRef.current.start({
            onChunk: (base64) => {
              if (ws.readyState === WebSocket.OPEN) {
                ws.send(JSON.stringify({ type: "audio", data: base64 }));
              }
            },
          });
          break;

        case "audio":
          setStatus("speaking");
          playbackRef.current.enqueue(msg.data, msg.sample_rate || 24000);
          break;

        case "transcript": {
          const t: Transcript = {
            role: msg.role,
            text: msg.text,
            isFinal: msg.is_final,
          };
          setTranscript(t);
          if (msg.is_final) {
            setTranscripts((prev) => {
              const next = [...prev, t];
              transcriptsRef.current = next;
              return next;
            });
          }
          if (msg.role === "user" && msg.is_final) {
            setStatus("listening");
          }
          break;
        }

        case "tool_call":
          setStatus("tool_calling");
          setActiveToolCall({ toolCallId: "", toolName: msg.name });
          break;

        case "tool_result":
          setActiveToolCall(null);
          if (msg.data) {
            setVoiceMessages((prev) => {
              const next = [
                ...prev,
                {
                  id: uuidv4(),
                  role: "assistant" as const,
                  content: "",
                  timestamp: Date.now(),
                  toolData: msg.data,
                },
              ];
              voiceMessagesRef.current = next;
              return next;
            });
          }
          break;

        case "interrupted":
          // Barge-in: agent was interrupted — flush queued audio immediately
          playbackRef.current.flush();
          setStatus("listening");
          break;

        case "error":
          console.error("[Voice] Agent error:", msg.message);
          setStatus("error");
          break;

        case "stopped":
          cleanup();
          break;
      }
    },
    [],
  );

  const startVoice = useCallback(() => {
    if (wsRef.current) return;
    setStatus("connecting");

    const ws = new WebSocket(WS_URL);
    wsRef.current = ws;

    ws.onopen = () => {
      ws.send(JSON.stringify({ type: "start", language }));
    };

    ws.onmessage = handleMessage(ws);

    ws.onerror = () => {
      setStatus("error");
      cleanup();
    };

    ws.onclose = () => {
      // Only trigger cleanup if we're not in a rotation (wsRef still points to old ws)
      if (wsRef.current === null) {
        cleanup();
      }
    };

    startRotationTimer(ws);
  }, [language, handleMessage, startRotationTimer]);

  const stopVoice = useCallback(() => {
    clearRotationTimers();
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ type: "stop" }));
    }
    cleanup();
  }, [clearRotationTimers]);

  function cleanup() {
    clearRotationTimers();
    captureRef.current.stop();
    playbackRef.current.stop();
    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }
    setStatus("idle");
    setTranscripts([]);
    setTranscript(null);
    setActiveToolCall(null);
    setVoiceMessages([]);
    transcriptsRef.current = [];
    voiceMessagesRef.current = [];
  }

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      clearRotationTimers();
    };
  }, [clearRotationTimers]);

  return {
    status,
    transcript,
    transcripts,
    activeToolCall,
    voiceMessages,
    language,
    sessionTimeLeft,
    startVoice,
    stopVoice,
  };
}
