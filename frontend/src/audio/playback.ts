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
