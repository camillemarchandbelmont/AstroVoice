# Phase 1 — Voice MVP (LLM + Transport + Frontend)

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add real-time voice conversations to AstroVoice using Amazon Nova Sonic on Bedrock, while preserving the existing text chat.

**Architecture:** The backend gains a WebSocket `/ws` endpoint that bridges browser audio to a Strands `BidiAgent` + `BidiNovaSonicModel`. The frontend adds a voice mode with microphone capture (AudioWorklet, 16kHz PCM16 mono) and audio playback, alongside the existing text chat. Both modes share the same tools, SOP, and memory.

**Tech Stack:** Strands `BidiAgent` (experimental), `BidiNovaSonicModel` (`amazon.nova-sonic-v1:0`), FastAPI WebSocket, Web Audio API / AudioWorklet, React 19.

---

## File Structure

### New files
- `backend/app/voice/bidi_agent.py` — Creates and configures the BidiAgent with Nova Sonic
- `backend/app/voice/ws_handler.py` — FastAPI WebSocket endpoint bridging browser ↔ BidiAgent
- `backend/app/voice/__init__.py` — Package init
- `frontend/src/hooks/useVoiceAgent.ts` — WebSocket + audio capture/playback hook
- `frontend/src/components/VoiceButton.tsx` — Mic toggle button with visual feedback
- `frontend/src/components/TranscriptOverlay.tsx` — Real-time transcript display
- `frontend/src/audio/capture.ts` — AudioWorklet-based mic capture (PCM16 → base64)
- `frontend/src/audio/playback.ts` — PCM audio queue player
- `frontend/src/audio/pcm-capture-processor.js` — AudioWorklet processor (runs in audio thread)
- `backend/tests/test_voice_ws.py` — WebSocket endpoint tests

### Modified files
- `backend/app/main.py` — Add WebSocket route + voice imports
- `backend/app/config.py` — Add Nova Sonic config fields
- `backend/pyproject.toml` — Add `strands-agents[bidi]` extra
- `frontend/src/App.tsx` — Add voice mode toggle
- `frontend/src/types/index.ts` — Add voice-related types
- `frontend/vite.config.ts` — Add WebSocket proxy

---

## Task 1: Backend — Install BidiAgent dependencies and config

**Files:**
- Modify: `backend/pyproject.toml`
- Modify: `backend/app/config.py`

- [ ] **Step 1: Add bidi dependency**

In `backend/pyproject.toml`, add to the dependencies list:

```toml
"strands-agents[bidi]>=0.1",
```

- [ ] **Step 2: Install**

Run: `cd backend && uv sync` (or `pip install -e .`)
Expected: `strands.experimental.bidi` importable, `aws_sdk_bedrock_runtime` installed.

Run verification:
```bash
cd backend && .venv/Scripts/python.exe -c "from strands.experimental.bidi import BidiAgent; print('OK')"
```

- [ ] **Step 3: Add voice config to settings**

In `backend/app/config.py`, add these fields to `Settings`:

```python
# Voice (Nova Sonic)
NOVA_SONIC_MODEL_ID: str = "amazon.nova-sonic-v1:0"
NOVA_SONIC_VOICE: str = "ambre"  # French female voice
NOVA_SONIC_REGION: str = "us-east-1"  # Nova Sonic availability
```

- [ ] **Step 4: Commit**

```bash
git add backend/pyproject.toml backend/app/config.py
git commit -m "feat: add BidiAgent dependency and Nova Sonic config"
```

---

## Task 2: Backend — Create BidiAgent factory

**Files:**
- Create: `backend/app/voice/__init__.py`
- Create: `backend/app/voice/bidi_agent.py`
- Test: `backend/tests/test_voice_config.py`

- [ ] **Step 1: Write failing test**

Create `backend/tests/test_voice_config.py`:

```python
"""Tests for voice BidiAgent configuration."""

import pytest


def test_create_bidi_agent_returns_bidi_agent():
    from app.voice.bidi_agent import create_bidi_agent

    agent = create_bidi_agent()
    assert agent is not None
    assert hasattr(agent, "start")
    assert hasattr(agent, "send")
    assert hasattr(agent, "receive")
    assert hasattr(agent, "stop")


def test_bidi_agent_has_all_tools():
    from app.voice.bidi_agent import create_bidi_agent

    agent = create_bidi_agent()
    tool_names = agent.tool_names
    assert "get_natal_chart" in tool_names
    assert "draw_cards" in tool_names
    assert "memory_read" in tool_names
    assert "memory_write" in tool_names
    assert "kb_search" in tool_names
    assert len(tool_names) == 9
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd backend && .venv/Scripts/python.exe -m pytest tests/test_voice_config.py -v`
Expected: FAIL (module not found)

- [ ] **Step 3: Create the voice package and BidiAgent factory**

Create `backend/app/voice/__init__.py`:

```python
"""Voice module — BidiAgent with Nova Sonic for real-time voice conversations."""
```

Create `backend/app/voice/bidi_agent.py`:

```python
"""BidiAgent factory — Creates a Strands BidiAgent with Nova Sonic.

Reuses the same tools, SOP, and personas as the text agent.
"""

import logging

from strands.experimental.bidi import BidiAgent
from strands.experimental.bidi.models.nova_sonic import BidiNovaSonicModel

from app.agent.astrovoice_agent import ALL_TOOLS
from app.agent.sop import build_system_prompt
from app.agent.personas import DEFAULT_PERSONA
from app.config import settings

logger = logging.getLogger(__name__)


def create_bidi_agent(persona_id: str | None = None) -> BidiAgent:
    """Create a BidiAgent with Nova Sonic for voice conversations.

    Uses the same tools and SOP as the text agent.
    """
    from app.agent.personas import ALL_PERSONAS

    persona = ALL_PERSONAS.get(persona_id, DEFAULT_PERSONA) if persona_id else DEFAULT_PERSONA
    system_prompt = build_system_prompt(persona)

    model = BidiNovaSonicModel(
        model_id=settings.NOVA_SONIC_MODEL_ID,
        provider_config={
            "audio": {
                "voice": settings.NOVA_SONIC_VOICE,
            },
        },
        client_config={
            "region": settings.NOVA_SONIC_REGION,
        },
    )

    agent = BidiAgent(
        model=model,
        system_prompt=system_prompt,
        tools=ALL_TOOLS,
    )

    logger.info(
        "BidiAgent created with model=%s, voice=%s, %d tools",
        settings.NOVA_SONIC_MODEL_ID,
        settings.NOVA_SONIC_VOICE,
        len(ALL_TOOLS),
    )
    return agent
```

- [ ] **Step 4: Run tests**

Run: `cd backend && .venv/Scripts/python.exe -m pytest tests/test_voice_config.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/app/voice/ backend/tests/test_voice_config.py
git commit -m "feat: add BidiAgent factory with Nova Sonic model"
```

---

## Task 3: Backend — WebSocket handler bridging browser ↔ BidiAgent

**Files:**
- Create: `backend/app/voice/ws_handler.py`
- Modify: `backend/app/main.py`
- Test: `backend/tests/test_voice_ws.py`

- [ ] **Step 1: Write failing test**

Create `backend/tests/test_voice_ws.py`:

```python
"""Tests for the voice WebSocket endpoint."""

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.mark.integration
def test_ws_endpoint_exists():
    """The /ws endpoint should accept WebSocket connections."""
    client = TestClient(app)
    # WebSocket upgrade on a non-ws client should return 403
    response = client.get("/ws")
    assert response.status_code in (403, 426)  # Forbidden or Upgrade Required


def test_ws_ping_route():
    """Health check still works after adding WS route."""
    client = TestClient(app)
    response = client.get("/ping")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd backend && .venv/Scripts/python.exe -m pytest tests/test_voice_ws.py -v -k "not integration"`
Expected: FAIL (no /ws route yet)

- [ ] **Step 3: Create the WebSocket handler**

Create `backend/app/voice/ws_handler.py`:

```python
"""WebSocket handler bridging browser audio to BidiAgent.

Protocol (JSON messages over WebSocket):

Browser → Backend:
  {"type": "start"}                           — Start voice session
  {"type": "audio", "data": "<base64 pcm>"}  — Audio chunk from mic
  {"type": "text", "text": "..."}             — Text input (fallback)
  {"type": "stop"}                            — End voice session

Backend → Browser:
  {"type": "audio", "data": "<base64 pcm>", "sample_rate": 24000}  — Audio from Nova
  {"type": "transcript", "role": "user"|"assistant", "text": "...", "is_final": bool}
  {"type": "tool_call", "name": "...", "args": "..."}
  {"type": "tool_result", "name": "...", "content": "..."}
  {"type": "error", "message": "..."}
  {"type": "started"}                         — Session ready
  {"type": "stopped"}                         — Session ended
"""

import asyncio
import json
import logging

from fastapi import WebSocket, WebSocketDisconnect

from app.voice.bidi_agent import create_bidi_agent

logger = logging.getLogger(__name__)


async def voice_ws_handler(ws: WebSocket) -> None:
    """Handle a single voice WebSocket session."""
    await ws.accept()
    agent = None
    receive_task = None

    try:
        # Wait for "start" message
        raw = await ws.receive_text()
        msg = json.loads(raw)
        if msg.get("type") != "start":
            await ws.send_json({"type": "error", "message": "Expected start message"})
            await ws.close()
            return

        # Create and start the BidiAgent
        agent = create_bidi_agent()
        await agent.start()
        await ws.send_json({"type": "started"})
        logger.info("Voice session started")

        # Background task: forward BidiAgent output events → WebSocket
        async def forward_output():
            try:
                async for event in agent.receive():
                    event_type = event.get("type", "")

                    if event_type == "bidi_audio_stream":
                        await ws.send_json({
                            "type": "audio",
                            "data": event["audio"],
                            "sample_rate": event.get("sample_rate", 24000),
                        })

                    elif event_type == "bidi_transcript_stream":
                        await ws.send_json({
                            "type": "transcript",
                            "role": event["role"],
                            "text": event.get("current_transcript") or event["text"],
                            "is_final": event.get("is_final", False),
                        })

                    elif event_type == "bidi_tool_use":
                        await ws.send_json({
                            "type": "tool_call",
                            "name": event.get("name", ""),
                            "args": str(event.get("input", "")),
                        })

                    elif event_type == "bidi_tool_result":
                        await ws.send_json({
                            "type": "tool_result",
                            "name": event.get("name", ""),
                            "content": str(event.get("content", "")),
                        })

                    elif event_type == "bidi_interruption":
                        await ws.send_json({"type": "interrupted"})

            except WebSocketDisconnect:
                pass
            except Exception as e:
                logger.error("Output forwarding error: %s", e)
                try:
                    await ws.send_json({"type": "error", "message": str(e)})
                except Exception:
                    pass

        receive_task = asyncio.create_task(forward_output())

        # Main loop: forward WebSocket input → BidiAgent
        while True:
            raw = await ws.receive_text()
            msg = json.loads(raw)
            msg_type = msg.get("type", "")

            if msg_type == "audio":
                await agent.send({
                    "type": "bidi_audio_input",
                    "audio": msg["data"],
                    "format": "pcm",
                    "sample_rate": 16000,
                    "channels": 1,
                })

            elif msg_type == "text":
                await agent.send(msg.get("text", ""))

            elif msg_type == "stop":
                break

    except WebSocketDisconnect:
        logger.info("Voice WebSocket disconnected")
    except Exception as e:
        logger.error("Voice session error: %s", e)
        try:
            await ws.send_json({"type": "error", "message": str(e)})
        except Exception:
            pass
    finally:
        if receive_task and not receive_task.done():
            receive_task.cancel()
            try:
                await receive_task
            except asyncio.CancelledError:
                pass
        if agent:
            try:
                await agent.stop()
            except Exception:
                pass
        await ws.send_json({"type": "stopped"})
        logger.info("Voice session ended")
```

- [ ] **Step 4: Register the WebSocket route in main.py**

Add to `backend/app/main.py` after the existing imports:

```python
from fastapi import WebSocket
from app.voice.ws_handler import voice_ws_handler
```

Add after the `agent_endpoint` function:

```python
@app.websocket("/ws")
async def voice_endpoint(ws: WebSocket):
    """WebSocket endpoint for real-time voice conversations with Nova Sonic."""
    await voice_ws_handler(ws)
```

- [ ] **Step 5: Run tests**

Run: `cd backend && .venv/Scripts/python.exe -m pytest tests/test_voice_ws.py -v -k "not integration"`
Expected: PASS

Also run existing tests:
Run: `cd backend && .venv/Scripts/python.exe -m pytest tests/ --tb=short -q`
Expected: All pass (no regressions)

- [ ] **Step 6: Commit**

```bash
git add backend/app/voice/ws_handler.py backend/app/main.py backend/tests/test_voice_ws.py
git commit -m "feat: add WebSocket /ws endpoint bridging browser to BidiAgent"
```

---

## Task 4: Frontend — Audio capture with AudioWorklet

**Files:**
- Create: `frontend/src/audio/pcm-capture-processor.js`
- Create: `frontend/src/audio/capture.ts`

- [ ] **Step 1: Create the AudioWorklet processor**

This runs in the audio rendering thread. It accumulates PCM samples into 16kHz 16-bit mono chunks and posts them to the main thread.

Create `frontend/public/pcm-capture-processor.js` (must be in public/ for Worklet loading):

```javascript
/**
 * AudioWorklet processor that captures PCM16 mono at 16kHz.
 *
 * Browser mic is typically 48kHz — we downsample by picking every Nth sample.
 * Posts Float32 chunks to main thread; encoding to Int16 + base64 happens there.
 */
class PCMCaptureProcessor extends AudioWorkletProcessor {
  constructor() {
    super();
    this._buffer = [];
    // We'll downsample from sampleRate to 16000
    this._ratio = sampleRate / 16000;
    this._accumulator = 0;
  }

  process(inputs) {
    const input = inputs[0];
    if (!input || !input[0]) return true;

    const samples = input[0]; // Float32Array, mono channel

    for (let i = 0; i < samples.length; i++) {
      this._accumulator++;
      if (this._accumulator >= this._ratio) {
        this._accumulator -= this._ratio;
        this._buffer.push(samples[i]);
      }
    }

    // Send chunks of ~512 samples (~32ms at 16kHz)
    if (this._buffer.length >= 512) {
      this.port.postMessage(new Float32Array(this._buffer));
      this._buffer = [];
    }

    return true;
  }
}

registerProcessor("pcm-capture-processor", PCMCaptureProcessor);
```

- [ ] **Step 2: Create the capture module**

Create `frontend/src/audio/capture.ts`:

```typescript
/**
 * Microphone capture via AudioWorklet.
 *
 * Captures PCM16 mono at 16kHz, encodes as base64, and calls onChunk.
 */

export interface CaptureOptions {
  onChunk: (base64Pcm: string) => void;
}

export class AudioCapture {
  private ctx: AudioContext | null = null;
  private stream: MediaStream | null = null;
  private workletNode: AudioWorkletNode | null = null;
  private _started = false;

  async start(opts: CaptureOptions): Promise<void> {
    if (this._started) return;

    this.ctx = new AudioContext({ sampleRate: 48000 });
    await this.ctx.audioWorklet.addModule("/pcm-capture-processor.js");

    this.stream = await navigator.mediaDevices.getUserMedia({
      audio: { channelCount: 1, sampleRate: 48000, echoCancellation: true, noiseSuppression: true },
    });

    const source = this.ctx.createMediaStreamSource(this.stream);
    this.workletNode = new AudioWorkletNode(this.ctx, "pcm-capture-processor");

    this.workletNode.port.onmessage = (e: MessageEvent<Float32Array>) => {
      const float32 = e.data;
      const pcm16 = float32ToInt16(float32);
      const base64 = arrayBufferToBase64(pcm16.buffer);
      opts.onChunk(base64);
    };

    source.connect(this.workletNode);
    // Don't connect to destination — we don't want to hear our own mic
    this._started = true;
  }

  stop(): void {
    if (this.workletNode) {
      this.workletNode.disconnect();
      this.workletNode = null;
    }
    if (this.stream) {
      this.stream.getTracks().forEach((t) => t.stop());
      this.stream = null;
    }
    if (this.ctx) {
      this.ctx.close();
      this.ctx = null;
    }
    this._started = false;
  }

  get started(): boolean {
    return this._started;
  }
}

/** Convert Float32 [-1,1] to Int16 [-32768,32767]. */
function float32ToInt16(float32: Float32Array): Int16Array {
  const int16 = new Int16Array(float32.length);
  for (let i = 0; i < float32.length; i++) {
    const s = Math.max(-1, Math.min(1, float32[i]));
    int16[i] = s < 0 ? s * 0x8000 : s * 0x7fff;
  }
  return int16;
}

/** Convert ArrayBuffer to base64 string. */
function arrayBufferToBase64(buffer: ArrayBuffer): string {
  const bytes = new Uint8Array(buffer);
  let binary = "";
  for (let i = 0; i < bytes.length; i++) {
    binary += String.fromCharCode(bytes[i]);
  }
  return btoa(binary);
}
```

- [ ] **Step 3: Commit**

```bash
git add frontend/public/pcm-capture-processor.js frontend/src/audio/capture.ts
git commit -m "feat: add AudioWorklet mic capture (PCM16 16kHz mono)"
```

---

## Task 5: Frontend — Audio playback queue

**Files:**
- Create: `frontend/src/audio/playback.ts`

- [ ] **Step 1: Create the playback module**

Create `frontend/src/audio/playback.ts`:

```typescript
/**
 * Audio playback queue for streaming PCM from Nova Sonic.
 *
 * Receives base64-encoded PCM16 chunks, decodes them, and plays them
 * in sequence using Web Audio API with gapless buffering.
 */

export class AudioPlayback {
  private ctx: AudioContext | null = null;
  private nextStartTime = 0;
  private _playing = false;

  start(): void {
    if (this._playing) return;
    this.ctx = new AudioContext({ sampleRate: 24000 });
    this.nextStartTime = this.ctx.currentTime;
    this._playing = true;
  }

  /** Enqueue a base64-encoded PCM16 chunk for playback. */
  enqueue(base64Pcm: string, sampleRate = 24000): void {
    if (!this.ctx || !this._playing) return;

    const pcm16 = base64ToInt16(base64Pcm);
    const float32 = int16ToFloat32(pcm16);

    const buffer = this.ctx.createBuffer(1, float32.length, sampleRate);
    buffer.getChannelData(0).set(float32);

    const source = this.ctx.createBufferSource();
    source.buffer = buffer;
    source.connect(this.ctx.destination);

    // Schedule gapless playback
    const now = this.ctx.currentTime;
    if (this.nextStartTime < now) {
      this.nextStartTime = now;
    }
    source.start(this.nextStartTime);
    this.nextStartTime += buffer.duration;
  }

  /** Immediately stop all playback (e.g., on interruption). */
  flush(): void {
    if (this.ctx) {
      this.ctx.close();
      this.ctx = new AudioContext({ sampleRate: 24000 });
      this.nextStartTime = this.ctx.currentTime;
    }
  }

  stop(): void {
    if (this.ctx) {
      this.ctx.close();
      this.ctx = null;
    }
    this._playing = false;
    this.nextStartTime = 0;
  }

  get playing(): boolean {
    return this._playing;
  }
}

/** Decode base64 string to Int16Array. */
function base64ToInt16(base64: string): Int16Array {
  const binary = atob(base64);
  const bytes = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i++) {
    bytes[i] = binary.charCodeAt(i);
  }
  return new Int16Array(bytes.buffer);
}

/** Convert Int16 [-32768,32767] to Float32 [-1,1]. */
function int16ToFloat32(int16: Int16Array): Float32Array {
  const float32 = new Float32Array(int16.length);
  for (let i = 0; i < int16.length; i++) {
    float32[i] = int16[i] / 0x8000;
  }
  return float32;
}
```

- [ ] **Step 2: Commit**

```bash
git add frontend/src/audio/playback.ts
git commit -m "feat: add PCM audio playback queue with gapless buffering"
```

---

## Task 6: Frontend — useVoiceAgent hook

**Files:**
- Modify: `frontend/src/types/index.ts`
- Create: `frontend/src/hooks/useVoiceAgent.ts`
- Modify: `frontend/vite.config.ts`

- [ ] **Step 1: Add voice types**

Add to `frontend/src/types/index.ts`:

```typescript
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
```

- [ ] **Step 2: Add WebSocket proxy to Vite config**

In `frontend/vite.config.ts`, add inside the `proxy` block:

```typescript
"/ws": {
  target: "http://127.0.0.1:8001",
  ws: true,
},
```

- [ ] **Step 3: Create the useVoiceAgent hook**

Create `frontend/src/hooks/useVoiceAgent.ts`:

```typescript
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
```

- [ ] **Step 4: Commit**

```bash
git add frontend/src/types/index.ts frontend/src/hooks/useVoiceAgent.ts frontend/vite.config.ts
git commit -m "feat: add useVoiceAgent hook with WebSocket + audio I/O"
```

---

## Task 7: Frontend — VoiceButton and TranscriptOverlay components

**Files:**
- Create: `frontend/src/components/VoiceButton.tsx`
- Create: `frontend/src/components/TranscriptOverlay.tsx`

- [ ] **Step 1: Create VoiceButton**

Create `frontend/src/components/VoiceButton.tsx`:

```tsx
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
```

- [ ] **Step 2: Create TranscriptOverlay**

Create `frontend/src/components/TranscriptOverlay.tsx`:

```tsx
/**
 * TranscriptOverlay — Shows real-time speech-to-text transcript.
 */

import type { Transcript, VoiceStatus } from "../types";

interface TranscriptOverlayProps {
  status: VoiceStatus;
  transcript: Transcript | null;
}

export default function TranscriptOverlay({ status, transcript }: TranscriptOverlayProps) {
  if (status === "idle") return null;

  return (
    <div className="fixed bottom-28 left-1/2 -translate-x-1/2 max-w-lg w-full px-4 z-50">
      <div className="rounded-2xl bg-gray-900/90 backdrop-blur-sm border border-gray-700/50 px-5 py-3 shadow-2xl">
        {/* Status indicator */}
        <div className="flex items-center gap-2 mb-1">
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

        {/* Transcript text */}
        {transcript && (
          <p className={`text-sm leading-relaxed ${
            transcript.role === "user" ? "text-gray-300" : "text-purple-200"
          } ${!transcript.isFinal ? "opacity-60" : ""}`}>
            {transcript.text}
          </p>
        )}
      </div>
    </div>
  );
}
```

- [ ] **Step 3: Add voice-pulse animation to index.css**

Add to `frontend/src/index.css`:

```css
/* Voice mode pulsing ring */
@keyframes voice-pulse {
  0%, 100% { box-shadow: 0 0 0 0 currentColor; opacity: 1; }
  50% { box-shadow: 0 0 0 6px currentColor; opacity: 0.4; }
}

.voice-pulse {
  animation: voice-pulse 1.5s ease-in-out infinite;
}
```

- [ ] **Step 4: Commit**

```bash
git add frontend/src/components/VoiceButton.tsx frontend/src/components/TranscriptOverlay.tsx frontend/src/index.css
git commit -m "feat: add VoiceButton and TranscriptOverlay components"
```

---

## Task 8: Frontend — Integrate voice mode into App

**Files:**
- Modify: `frontend/src/App.tsx`
- Modify: `frontend/src/components/ChatInput.tsx`

- [ ] **Step 1: Add voice button to ChatInput**

In `frontend/src/components/ChatInput.tsx`, import and add the VoiceButton next to the send button:

```tsx
import VoiceButton from "./VoiceButton";
import type { VoiceStatus } from "../types";
```

Add props:
```typescript
interface ChatInputProps {
  onSend: (content: string) => void;
  disabled: boolean;
  voiceStatus: VoiceStatus;
  onVoiceStart: () => void;
  onVoiceStop: () => void;
}
```

Add the `VoiceButton` in the input row, next to the send button:
```tsx
<VoiceButton status={voiceStatus} onStart={onVoiceStart} onStop={onVoiceStop} />
```

- [ ] **Step 2: Wire up voice in App.tsx**

Update `frontend/src/App.tsx`:

```tsx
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

  // Use voice tool call indicator when in voice mode
  const effectiveToolCall = voice.status !== "idle" ? voice.activeToolCall : activeToolCall;

  return (
    <div className="h-screen flex flex-col bg-gray-950 text-gray-100">
      <SessionHeader status={status} onReset={resetSession} />
      <ChatWindow
        messages={messages}
        activeToolCall={effectiveToolCall}
        status={status}
        onSendSuggestion={sendMessage}
      />
      <TranscriptOverlay status={voice.status} transcript={voice.transcript} />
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
```

- [ ] **Step 3: Verify TypeScript compiles**

Run: `cd frontend && npx tsc --noEmit`
Expected: No errors

- [ ] **Step 4: Commit**

```bash
git add frontend/src/App.tsx frontend/src/components/ChatInput.tsx
git commit -m "feat: integrate voice mode into App with mic button and transcript overlay"
```

---

## Task 9: End-to-end verification

- [ ] **Step 1: Run all backend tests**

Run: `cd backend && .venv/Scripts/python.exe -m pytest tests/ --tb=short -q`
Expected: All pass

- [ ] **Step 2: Run frontend type check**

Run: `cd frontend && npx tsc --noEmit`
Expected: No errors

- [ ] **Step 3: Start backend and frontend**

```bash
# Backend (PowerShell for PYTHONUTF8)
cd backend && powershell.exe -Command "& { $env:PYTHONUTF8='1'; $env:BACKEND_PORT='8001'; .\.venv\Scripts\python.exe run.py }"

# Frontend
cd frontend && npm run dev
```

- [ ] **Step 4: Manual test — text chat still works**

Open http://localhost:3000, send a text message. Should work as before.

- [ ] **Step 5: Manual test — voice mode**

Click the microphone button. Grant mic permission. Speak "Bonjour ASTRA".
Expected:
- Status changes to "listening" (green pulse)
- Transcript overlay shows your speech
- ASTRA responds with voice (audio plays) + transcript
- Tools execute during voice (if asking for a tarot draw)
- Click stop to end voice session

- [ ] **Step 6: Final commit**

```bash
git add -A
git commit -m "feat: Phase 1 voice MVP — Nova Sonic + WebSocket + AudioWorklet"
```
