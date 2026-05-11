import Phaser from 'phaser';
import { COLORS } from '../config/gameConfig';

/**
 * Generates all procedural textures for the game.
 * No external assets are loaded.
 */
export class BootScene extends Phaser.Scene {
  constructor() {
    super({ key: 'Boot' });
  }

  create(): void {
    this.makePlaneTexture('plane', 0xffffff);
    this.makeGateTexture('gate-post', COLORS.neonCyan);
    this.makeRingTexture('boost-ring', COLORS.neonYellow);
    this.makeOrbTexture('fuel-orb', COLORS.neonGreen);
    this.makeMineTexture('mine', COLORS.warningRed);
    this.makeBarTexture('laser-bar', COLORS.neonMagenta);
    this.makeBarrierTexture('barrier', COLORS.neonMagenta);
    this.makeMissileTexture('missile', COLORS.warningRed);
    this.makeParticleTexture('particle', 0xffffff);
    this.makeStarTexture('star', 0xffffff);

    this.scene.start('MainMenu');
  }

  // White silhouette so we can tint per-skin
  private makePlaneTexture(key: string, color: number): void {
    const g = this.add.graphics({ x: 0, y: 0 });
    g.fillStyle(color, 1);
    // Body
    g.beginPath();
    g.moveTo(0, 18);
    g.lineTo(46, 12);
    g.lineTo(56, 18);
    g.lineTo(46, 24);
    g.lineTo(0, 18);
    g.closePath();
    g.fillPath();
    // Wings
    g.fillTriangle(18, 18, 30, 4, 38, 18);
    g.fillTriangle(18, 18, 30, 32, 38, 18);
    // Tail
    g.fillTriangle(2, 18, 12, 8, 14, 18);
    g.fillTriangle(2, 18, 12, 28, 14, 18);
    g.generateTexture(key, 60, 36);
    g.destroy();
  }

  private makeGateTexture(key: string, color: number): void {
    const g = this.add.graphics();
    g.fillStyle(color, 1);
    g.fillRoundedRect(0, 0, 18, 60, 6);
    g.fillStyle(0xffffff, 0.5);
    g.fillRoundedRect(4, 6, 10, 48, 4);
    g.generateTexture(key, 18, 60);
    g.destroy();
  }

  private makeRingTexture(key: string, color: number): void {
    const size = 96;
    const g = this.add.graphics();
    g.lineStyle(8, color, 1);
    g.strokeCircle(size / 2, size / 2, size / 2 - 8);
    g.lineStyle(2, 0xffffff, 0.8);
    g.strokeCircle(size / 2, size / 2, size / 2 - 14);
    g.generateTexture(key, size, size);
    g.destroy();
  }

  private makeOrbTexture(key: string, color: number): void {
    const g = this.add.graphics();
    g.fillStyle(color, 1);
    g.fillCircle(16, 16, 14);
    g.fillStyle(0xffffff, 0.6);
    g.fillCircle(12, 12, 5);
    g.generateTexture(key, 32, 32);
    g.destroy();
  }

  private makeMineTexture(key: string, color: number): void {
    const g = this.add.graphics();
    g.fillStyle(color, 1);
    g.fillCircle(20, 20, 14);
    g.fillStyle(0xffffff, 0.9);
    g.fillCircle(20, 20, 5);
    g.lineStyle(2, color, 1);
    for (let i = 0; i < 8; i++) {
      const a = (i / 8) * Math.PI * 2;
      const x1 = 20 + Math.cos(a) * 14;
      const y1 = 20 + Math.sin(a) * 14;
      const x2 = 20 + Math.cos(a) * 19;
      const y2 = 20 + Math.sin(a) * 19;
      g.beginPath();
      g.moveTo(x1, y1);
      g.lineTo(x2, y2);
      g.strokePath();
    }
    g.generateTexture(key, 40, 40);
    g.destroy();
  }

  private makeBarTexture(key: string, color: number): void {
    const g = this.add.graphics();
    g.fillStyle(color, 1);
    g.fillRect(0, 0, 220, 12);
    g.fillStyle(0xffffff, 0.6);
    g.fillRect(0, 4, 220, 4);
    g.generateTexture(key, 220, 12);
    g.destroy();
  }

  private makeBarrierTexture(key: string, color: number): void {
    const g = this.add.graphics();
    g.fillStyle(color, 1);
    g.fillRect(0, 0, 160, 18);
    g.fillStyle(0xffffff, 0.7);
    g.fillRect(72, 4, 16, 10);
    g.generateTexture(key, 160, 18);
    g.destroy();
  }

  private makeMissileTexture(key: string, color: number): void {
    const g = this.add.graphics();
    g.fillStyle(color, 1);
    g.fillTriangle(0, 8, 36, 0, 36, 16);
    g.fillRect(36, 0, 14, 16);
    g.fillStyle(0xffffff, 0.8);
    g.fillRect(40, 4, 8, 8);
    g.generateTexture(key, 50, 16);
    g.destroy();
  }

  private makeParticleTexture(key: string, color: number): void {
    const g = this.add.graphics();
    g.fillStyle(color, 1);
    g.fillCircle(6, 6, 6);
    g.generateTexture(key, 12, 12);
    g.destroy();
  }

  private makeStarTexture(key: string, color: number): void {
    const g = this.add.graphics();
    g.fillStyle(color, 1);
    g.fillRect(0, 0, 2, 2);
    g.generateTexture(key, 2, 2);
    g.destroy();
  }
}
