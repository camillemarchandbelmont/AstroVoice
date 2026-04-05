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
