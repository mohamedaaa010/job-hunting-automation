import Phaser from 'phaser';
import { COLORS, WORLD } from '../config/gameConfig';

/**
 * Missile with a 1s lock-on warning chevron, then flies in from the right.
 * Light homing capped so it remains dodgeable.
 */
export class Missile {
  public sprite: Phaser.Physics.Arcade.Image;
  public warning: Phaser.GameObjects.Triangle;
  public state: 'warning' | 'flying' | 'dead' = 'warning';
  public warningTimer = 1.0;
  private targetY: number;
  private speed = 520;
  private trailTime = 0;
  private particles: Phaser.GameObjects.Particles.ParticleEmitter;

  constructor(scene: Phaser.Scene, targetY: number) {
    this.targetY = targetY;
    this.warning = scene.add.triangle(
      WORLD.width - 30,
      targetY,
      0,
      -16,
      18,
      0,
      0,
      16,
      COLORS.warningRed
    );
    this.warning.setDepth(30);
    this.warning.setAlpha(0.9);
    scene.tweens.add({
      targets: this.warning,
      alpha: 0.25,
      yoyo: true,
      repeat: -1,
      duration: 180,
    });

    this.sprite = scene.physics.add.image(WORLD.width + 60, targetY, 'missile');
    this.sprite.setActive(false).setVisible(false);
    this.sprite.setDepth(15);
    const body = this.sprite.body as Phaser.Physics.Arcade.Body;
    body.setAllowGravity(false);
    body.setSize(this.sprite.width * 0.7, this.sprite.height * 0.7);

    this.particles = scene.add.particles(0, 0, 'particle', {
      lifespan: 280,
      speed: { min: 30, max: 90 },
      scale: { start: 0.7, end: 0 },
      alpha: { start: 0.9, end: 0 },
      tint: [0xffaa55, 0xff5544],
      blendMode: Phaser.BlendModes.ADD,
      emitting: false,
    });
    this.particles.setDepth(14);
  }

  update(dt: number, playerY: number, scrollSpeed: number): void {
    if (this.state === 'warning') {
      this.warningTimer -= dt;
      this.warning.y = this.targetY;
      if (this.warningTimer <= 0) {
        this.state = 'flying';
        this.warning.destroy();
        this.sprite.setActive(true).setVisible(true);
      }
      return;
    }
    if (this.state === 'flying') {
      // Move with scroll + own speed; mild homing
      const homing = Phaser.Math.Clamp((playerY - this.sprite.y) * dt * 1.6, -80 * dt, 80 * dt);
      this.sprite.y += homing;
      this.sprite.x -= (this.speed + scrollSpeed * 0.4) * dt;
      this.sprite.angle = Phaser.Math.Linear(
        this.sprite.angle,
        Math.atan2(playerY - this.sprite.y, -100) * Phaser.Math.RAD_TO_DEG,
        Math.min(1, dt * 6)
      );

      this.trailTime += dt;
      if (this.trailTime > 0.02) {
        this.trailTime = 0;
        this.particles.emitParticleAt(this.sprite.x + 18, this.sprite.y, 2);
      }
    }
  }

  isOffscreen(): boolean {
    return this.state === 'flying' && this.sprite.x < -80;
  }

  destroy(): void {
    this.state = 'dead';
    this.warning?.destroy();
    this.sprite.destroy();
    this.particles.destroy();
  }
}
