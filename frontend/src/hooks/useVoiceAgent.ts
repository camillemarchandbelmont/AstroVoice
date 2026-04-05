/**
 * useVoiceAgent — Real-time voice conversations via WebSocket + Nova Sonic.
 */

import { useState, useRef, useCallback } from "react";
import { AudioCapture } from "../audio/capture";
import { AudioPlayback } from "../audio/playback";
import type { VoiceStatus, Transcript, ActiveToolCall } from "../types";

export interface UseVoiceAgentReturn {
  status: VoiceStatus;
  transcript: Transcript | null;
  activeToolCall: ActiveToolCall | null;
  startVoice: () => void;
  stopVoice: () => void;
}

const WS_URL = `${window.location.protocol === "https:" ? "wss:" : "ws:"}//${window.location.host}/ws`;

export function useVoiceAgent(): UseVoiceAgentReturn {
  const [status, setStatus] = useState<VoiceStatus>("idle");
  const [transcript, setTranscript] = useState<Transcript | null>(null);
  const [activeToolCall, setActiveToolCall] = useState<ActiveToolCall | null>(null);

  const wsRef = useRef<WebSocket | null>(null);
  const captureRef = useRef<AudioCapture>(new AudioCapture());
  const playbackRef = useRef<AudioPlayback>(new AudioPlayback());

  const startVoice = useCallback(() => {
    if (wsRef.current) return;
    setStatus("connecting");

    const ws = new WebSocket(WS_URL);
    wsRef.current = ws;

    ws.onopen = () => {
      ws.send(JSON.stringify({ type: "start" }));
    };

    ws.onmessage = (e) => {
      const msg = JSON.parse(e.data);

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

        case "transcript":
          setTranscript({
            role: msg.role,
            text: msg.text,
            isFinal: msg.is_final,
          });
          if (msg.role === "user" && msg.is_final) {
            setStatus("listening");
          }
          break;

        case "tool_call":
          setStatus("tool_calling");
          setActiveToolCall({ toolCallId: "", toolName: msg.name });
          break;

        case "tool_result":
          setActiveToolCall(null);
          break;

        case "interrupted":
          playbackRef.current.flush();
          setStatus("listening");
          break;

        case "error":
          console.error("Voice error:", msg.message);
          setStatus("error");
          break;

        case "stopped":
          cleanup();
          break;
      }
    };

    ws.onerror = () => {
      setStatus("error");
      cleanup();
    };

    ws.onclose = () => {
      cleanup();
    };
  }, []);

  const stopVoice = useCallback(() => {
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ type: "stop" }));
    }
    cleanup();
  }, []);

  function cleanup() {
    captureRef.current.stop();
    playbackRef.current.stop();
    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }
    setStatus("idle");
    setActiveToolCall(null);
  }

  return { status, transcript, activeToolCall, startVoice, stopVoice };
}
