import Phaser from 'phaser';
import { COLORS, WORLD } from '../config/gameConfig';

/**
 * A vertical "gate" composed of two posts with an opening between them.
 * Top post fills from 0 → openTop; bottom post fills from openBottom → WORLD.height.
 * The center of the opening is a "perfect" sensor zone.
 */
export class Gate extends Phaser.GameObjects.Container {
  public topPost: Phaser.Physics.Arcade.Image;
  public bottomPost: Phaser.Physics.Arcade.Image;
  public passSensor: Phaser.GameObjects.Rectangle;
  public perfectSensor: Phaser.GameObjects.Rectangle;
  public scored = false;
  public openTop: number;
  public openBottom: number;

  constructor(scene: Phaser.Scene, x: number, openTop: number, openBottom: number) {
    super(scene, x, 0);
    scene.add.existing(this);
    this.openTop = openTop;
    this.openBottom = openBottom;

    const postW = 18;

    this.topPost = scene.physics.add.image(x, openTop / 2, 'gate-post');
    this.topPost.setDisplaySize(postW, openTop);
    this.topPost.setTint(COLORS.neonCyan);
    const tb = this.topPost.body as Phaser.Physics.Arcade.Body;
    tb.setAllowGravity(false);
    tb.setImmovable(true);

    this.bottomPost = scene.physics.add.image(
      x,
      openBottom + (WORLD.height - openBottom) / 2,
      'gate-post'
    );
    this.bottomPost.setDisplaySize(postW, WORLD.height - openBottom);
    this.bottomPost.setTint(COLORS.neonCyan);
    const bb = this.bottomPost.body as Phaser.Physics.Arcade.Body;
    bb.setAllowGravity(false);
    bb.setImmovable(true);

    const openMid = (openTop + openBottom) / 2;
    const openH = openBottom - openTop;

    // Sensor for passing-through credit (whole opening)
    this.passSensor = scene.add.rectangle(x, openMid, 12, openH, 0x000000, 0);
    scene.physics.add.existing(this.passSensor, false);
    const ps = this.passSensor.body as Phaser.Physics.Arcade.Body;
    ps.setAllowGravity(false);
    ps.setImmovable(true);
    (ps as Phaser.Physics.Arcade.Body).checkCollision.none = true;

    // Sensor for perfect bonus (thin band centered)
    this.perfectSensor = scene.add.rectangle(x, openMid, 8, Math.max(30, openH * 0.22), 0x000000, 0);
    scene.physics.add.existing(this.perfectSensor, false);
    const pps = this.perfectSensor.body as Phaser.Physics.Arcade.Body;
    pps.setAllowGravity(false);
    pps.setImmovable(true);
    (pps as Phaser.Physics.Arcade.Body).checkCollision.none = true;

    this.setDepth(8);
  }

  advance(dx: number): void {
    this.topPost.x += dx;
    this.bottomPost.x += dx;
    this.passSensor.x += dx;
    this.perfectSensor.x += dx;
  }

  get gateX(): number {
    return this.topPost.x;
  }

  isOffscreen(): boolean {
    return this.topPost.x < -40;
  }

  destroyAll(): void {
    this.topPost.destroy();
    this.bottomPost.destroy();
    this.passSensor.destroy();
    this.perfectSensor.destroy();
    this.destroy();
  }
}
