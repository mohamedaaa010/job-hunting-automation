import Phaser from 'phaser';
import { COLORS, WORLD } from '../config/gameConfig';

export class EffectsManager {
  private scene: Phaser.Scene;
  private flash: Phaser.GameObjects.Rectangle;
  private speedLines: Phaser.GameObjects.Particles.ParticleEmitter;
  private burst: Phaser.GameObjects.Particles.ParticleEmitter;

  constructor(scene: Phaser.Scene) {
    this.scene = scene;
    this.flash = scene.add
      .rectangle(0, 0, WORLD.width, WORLD.height, 0xffffff, 0)
      .setOrigin(0, 0)
      .setDepth(100)
      .setScrollFactor(0);

    this.speedLines = scene.add
      .particles(0, 0, 'particle', {
        x: { min: WORLD.width - 20, max: WORLD.width + 20 },
        y: { min: 0, max: WORLD.height },
        lifespan: 320,
        speedX: { min: -1100, max: -700 },
        scaleX: { start: 4, end: 1 },
        scaleY: { start: 0.4, end: 0.1 },
        alpha: { start: 0.6, end: 0 },
        tint: [COLORS.neonCyan, 0xffffff],
        blendMode: Phaser.BlendModes.ADD,
        frequency: 25,
        emitting: false,
      })
      .setDepth(25);

    this.burst = scene.add
      .particles(0, 0, 'particle', {
        lifespan: 600,
        speed: { min: 80, max: 280 },
        scale: { start: 1.4, end: 0 },
        alpha: { start: 1, end: 0 },
        blendMode: Phaser.BlendModes.ADD,
        emitting: false,
      })
      .setDepth(26);
  }

  setBoostActive(active: boolean): void {
    this.speedLines.emitting = active;
  }

  flashScreen(color: number, intensity = 0.6, durationMs = 220): void {
    this.flash.setFillStyle(color, 1);
    this.flash.alpha = intensity;
    this.scene.tweens.add({
      targets: this.flash,
      alpha: 0,
      duration: durationMs,
      ease: 'Cubic.out',
    });
  }

  shake(durationMs: number, intensity = 0.01): void {
    this.scene.cameras.main.shake(durationMs, intensity);
  }

  burstAt(x: number, y: number, color: number, count = 16): void {
    this.burst.setParticleTint(color);
    this.burst.emitParticleAt(x, y, count);
  }

  popupText(x: number, y: number, text: string, color: string): void {
    const t = this.scene.add
      .text(x, y, text, {
        fontFamily: 'Impact, sans-serif',
        fontSize: '28px',
        color,
        stroke: '#000',
        strokeThickness: 3,
      })
      .setOrigin(0.5)
      .setDepth(80);
    this.scene.tweens.add({
      targets: t,
      y: y - 60,
      alpha: 0,
      duration: 800,
      ease: 'Cubic.out',
      onComplete: () => t.destroy(),
    });
  }
}
