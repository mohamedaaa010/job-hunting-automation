import Phaser from 'phaser';

export type PickupKind = 'boost-ring' | 'fuel-orb';

export class Pickup {
  public sprite: Phaser.Physics.Arcade.Image;
  public kind: PickupKind;
  private bobTime = 0;
  private originY: number;

  constructor(scene: Phaser.Scene, x: number, y: number, kind: PickupKind) {
    this.kind = kind;
    this.originY = y;
    const texture = kind === 'boost-ring' ? 'boost-ring' : 'fuel-orb';
    this.sprite = scene.physics.add.image(x, y, texture);
    const body = this.sprite.body as Phaser.Physics.Arcade.Body;
    body.setAllowGravity(false);
    body.setCircle(kind === 'boost-ring' ? 40 : 14);
    this.sprite.setDepth(9);
    this.sprite.setData('kind', kind);
  }

  update(dt: number, dx: number): void {
    this.bobTime += dt;
    this.sprite.x += dx;
    this.sprite.y = this.originY + Math.sin(this.bobTime * 3) * 6;
    if (this.kind === 'boost-ring') this.sprite.angle += 60 * dt;
  }

  isOffscreen(): boolean {
    return this.sprite.x < -80;
  }

  destroy(): void {
    this.sprite.destroy();
  }
}
