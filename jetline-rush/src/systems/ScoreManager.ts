import Phaser from 'phaser';
import { SCORE } from '../config/gameConfig';

export type ScoreEventKind = 'gate' | 'perfect' | 'nearMiss' | 'ring' | 'fuel' | 'distance';

export interface ScorePopup {
  x: number;
  y: number;
  text: string;
  color: string;
}

export class ScoreManager {
  public score = 0;
  public distance = 0;
  public survivalTime = 0;
  public gates = 0;
  public perfectGates = 0;
  public nearMisses = 0;
  public combo = 1.0;
  public maxCombo = 1.0;
  public emitter = new Phaser.Events.EventEmitter();

  reset(): void {
    this.score = 0;
    this.distance = 0;
    this.survivalTime = 0;
    this.gates = 0;
    this.perfectGates = 0;
    this.nearMisses = 0;
    this.combo = 1.0;
    this.maxCombo = 1.0;
  }

  tick(dt: number, scrollSpeed: number): void {
    this.survivalTime += dt;
    const dDist = scrollSpeed * dt;
    this.distance += dDist;
    this.score += dDist * SCORE.distancePerPx;
  }

  award(kind: ScoreEventKind, x: number, y: number): void {
    let base = 0;
    let color = '#ffffff';
    switch (kind) {
      case 'gate':
        base = SCORE.gatePass;
        color = '#4cf3ff';
        this.gates += 1;
        this.bumpCombo();
        break;
      case 'perfect':
        base = SCORE.perfectGate;
        color = '#ffe066';
        this.perfectGates += 1;
        this.bumpCombo();
        break;
      case 'nearMiss':
        base = SCORE.nearMiss;
        color = '#ff88ff';
        this.nearMisses += 1;
        break;
      case 'ring':
        base = SCORE.boostRing;
        color = '#ffe066';
        this.bumpCombo();
        break;
      case 'fuel':
        base = 25;
        color = '#6dff9d';
        break;
      case 'distance':
        return;
    }
    const gain = base * this.combo;
    this.score += gain;
    this.emitter.emit('popup', {
      x,
      y,
      text: `+${Math.floor(gain)}`,
      color,
    } satisfies ScorePopup);
  }

  bumpCombo(): void {
    this.combo = Math.min(SCORE.comboMax, this.combo + SCORE.comboStep);
    if (this.combo > this.maxCombo) this.maxCombo = this.combo;
  }

  resetCombo(): void {
    if (this.combo > 1.01) {
      this.emitter.emit('combo-break');
    }
    this.combo = 1.0;
  }
}
