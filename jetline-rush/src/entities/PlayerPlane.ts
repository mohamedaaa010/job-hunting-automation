import Phaser from 'phaser';
import { PLAYER, SKINS, WORLD } from '../config/gameConfig';

export class PlayerPlane extends Phaser.Physics.Arcade.Sprite {
  public vy = 0;
  public energy: number = PLAYER.startEnergy;
  public alive = true;
  public boosting = false;
  public dodgeTimer = 0;
  private trailEmitter?: Phaser.GameObjects.Particles.ParticleEmitter;
  public skinIndex = 0;

  constructor(scene: Phaser.Scene, skinIndex: number) {
    super(scene, WORLD.playerX, WORLD.height / 2, 'plane');
    scene.add.existing(this);
    scene.physics.add.existing(this);
    this.setSkin(skinIndex);
    this.setDepth(20);

    const body = this.body as Phaser.Physics.Arcade.Body;
    body.setAllowGravity(false);
    body.setCircle(PLAYER.hitRadius, this.width / 2 - PLAYER.hitRadius, this.height / 2 - PLAYER.hitRadius);
    body.setCollideWorldBounds(false);
  }

  setSkin(idx: number): void {
    this.skinIndex = Phaser.Math.Clamp(idx, 0, SKINS.length - 1);
    const skin = SKINS[this.skinIndex];
    this.setTint(skin.color);
    if (this.trailEmitter) {
      this.trailEmitter.setParticleTint(skin.trail);
    }
  }

  attachTrail(emitter: Phaser.GameObjects.Particles.ParticleEmitter): void {
    this.trailEmitter = emitter;
    emitter.setParticleTint(SKINS[this.skinIndex].trail);
  }

  applyInput(vertical: number, boost: boolean, dt: number): void {
    if (!this.alive) return;
    this.boosting = boost && this.energy > 0;

    if (this.boosting) {
      this.energy = Math.max(0, this.energy - PLAYER.boostDrain * dt);
    } else {
      this.energy = Math.min(PLAYER.maxEnergy, this.energy + PLAYER.energyRefill * dt);
    }

    // Tiny downward drift to keep the game alive when no input
    const gravity = 90;
    this.vy += (vertical * PLAYER.accel + gravity) * dt;
    this.vy *= Math.pow(PLAYER.damping, dt * 60);
    this.vy = Phaser.Math.Clamp(this.vy, -PLAYER.maxVy, PLAYER.maxVy);

    this.y += this.vy * dt;

    if (this.dodgeTimer > 0) {
      this.dodgeTimer -= dt;
      this.angle += 720 * dt; // barrel roll
    } else {
      const target = Phaser.Math.Clamp(this.vy * PLAYER.rotationFactor, -40, 40);
      this.angle = Phaser.Math.Linear(this.angle, target, Math.min(1, dt * 8));
    }
  }

  triggerDodge(direction: -1 | 1): void {
    if (this.dodgeTimer > 0) return;
    this.dodgeTimer = 0.35;
    this.vy += direction * 250;
  }

  refillEnergy(amount: number): void {
    this.energy = Math.min(PLAYER.maxEnergy, this.energy + amount);
  }

  kill(): void {
    this.alive = false;
    this.setActive(false);
    (this.body as Phaser.Physics.Arcade.Body).enable = false;
  }
}
