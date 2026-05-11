import { STORAGE_KEYS } from '../config/gameConfig';
import { loadBool, saveBool } from '../utils/storage';

type AC = AudioContext | null;

/**
 * Tiny WebAudio synth wrapper. No assets.
 * Context is created lazily on first user gesture to satisfy autoplay policies.
 */
export class AudioManager {
  private ctx: AC = null;
  private master: GainNode | null = null;
  private muted: boolean;

  constructor() {
    this.muted = loadBool(STORAGE_KEYS.muted, false);
  }

  ensure(): void {
    if (this.ctx || typeof window === 'undefined') return;
    try {
      const Ctx =
        (window as typeof window & { webkitAudioContext?: typeof AudioContext })
          .AudioContext ??
        (window as typeof window & { webkitAudioContext?: typeof AudioContext })
          .webkitAudioContext;
      if (!Ctx) return;
      this.ctx = new Ctx();
      this.master = this.ctx.createGain();
      this.master.gain.value = this.muted ? 0 : 0.4;
      this.master.connect(this.ctx.destination);
    } catch {
      this.ctx = null;
    }
  }

  setMuted(muted: boolean): void {
    this.muted = muted;
    saveBool(STORAGE_KEYS.muted, muted);
    if (this.master) this.master.gain.value = muted ? 0 : 0.4;
  }

  toggleMuted(): boolean {
    this.setMuted(!this.muted);
    return this.muted;
  }

  isMuted(): boolean {
    return this.muted;
  }

  private tone(freq: number, durationMs: number, type: OscillatorType = 'sine', gain = 0.5): void {
    if (this.muted) return;
    this.ensure();
    if (!this.ctx || !this.master) return;
    const t0 = this.ctx.currentTime;
    const osc = this.ctx.createOscillator();
    const g = this.ctx.createGain();
    osc.type = type;
    osc.frequency.value = freq;
    g.gain.value = 0;
    g.gain.linearRampToValueAtTime(gain, t0 + 0.01);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + durationMs / 1000);
    osc.connect(g).connect(this.master);
    osc.start(t0);
    osc.stop(t0 + durationMs / 1000 + 0.05);
  }

  private chirp(fromFreq: number, toFreq: number, durationMs: number, gain = 0.5): void {
    if (this.muted) return;
    this.ensure();
    if (!this.ctx || !this.master) return;
    const t0 = this.ctx.currentTime;
    const osc = this.ctx.createOscillator();
    const g = this.ctx.createGain();
    osc.type = 'square';
    osc.frequency.setValueAtTime(fromFreq, t0);
    osc.frequency.exponentialRampToValueAtTime(Math.max(40, toFreq), t0 + durationMs / 1000);
    g.gain.value = 0;
    g.gain.linearRampToValueAtTime(gain, t0 + 0.01);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + durationMs / 1000);
    osc.connect(g).connect(this.master);
    osc.start(t0);
    osc.stop(t0 + durationMs / 1000 + 0.05);
  }

  private noiseBurst(durationMs: number, gain = 0.6): void {
    if (this.muted) return;
    this.ensure();
    if (!this.ctx || !this.master) return;
    const t0 = this.ctx.currentTime;
    const length = Math.floor(this.ctx.sampleRate * (durationMs / 1000));
    const buf = this.ctx.createBuffer(1, length, this.ctx.sampleRate);
    const data = buf.getChannelData(0);
    for (let i = 0; i < length; i++) data[i] = (Math.random() * 2 - 1) * (1 - i / length);
    const src = this.ctx.createBufferSource();
    src.buffer = buf;
    const g = this.ctx.createGain();
    g.gain.value = gain;
    src.connect(g).connect(this.master);
    src.start(t0);
  }

  playClick(): void { this.tone(680, 70, 'square', 0.25); }
  playGate(): void { this.tone(660, 90, 'triangle', 0.35); }
  playPerfect(): void {
    this.tone(880, 90, 'triangle', 0.35);
    setTimeout(() => this.tone(1320, 110, 'triangle', 0.3), 60);
  }
  playRing(): void {
    this.tone(990, 80, 'sine', 0.3);
    setTimeout(() => this.tone(1480, 100, 'sine', 0.3), 50);
  }
  playBoost(): void { this.chirp(220, 880, 240, 0.3); }
  playWarning(): void { this.tone(1200, 80, 'square', 0.3); }
  playCrash(): void {
    this.noiseBurst(420, 0.5);
    this.chirp(420, 60, 380, 0.35);
  }
}
