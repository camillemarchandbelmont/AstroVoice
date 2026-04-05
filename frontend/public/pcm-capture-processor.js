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
