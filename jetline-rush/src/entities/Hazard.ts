import Phaser from 'phaser';

export type HazardKind = 'laser' | 'mine' | 'barrier';

export class Hazard {
  public sprite: Phaser.Physics.Arcade.Image;
  public kind: HazardKind;
  private spin: number;
  private oscillateAmp = 0;
  private oscillateSpeed = 0;
  private originY = 0;
  private time = 0;

  constructor(scene: Phaser.Scene, x: number, y: number, kind: HazardKind) {
    this.kind = kind;
    let texture = 'mine';
    let spin = 0;
    switch (kind) {
      case 'laser':
        texture = 'laser-bar';
        spin = 60; // degrees per second
        break;
      case 'mine':
        texture = 'mine';
        this.oscillateAmp = 40 + Math.random() * 60;
        this.oscillateSpeed = 0.8 + Math.random() * 1.2;
        break;
      case 'barrier':
        texture = 'barrier';
        spin = 180;
        break;
    }
    this.spin = spin;
    this.sprite = scene.physics.add.image(x, y, texture);
    this.originY = y;
    const body = this.sprite.body as Phaser.Physics.Arcade.Body;
    body.setAllowGravity(false);
    body.setImmovable(true);
    if (kind === 'mine') {
      body.setCircle(14, this.sprite.width / 2 - 14, this.sprite.height / 2 - 14);
    } else {
      body.setSize(this.sprite.width * 0.85, this.sprite.height * 0.85);
    }
    this.sprite.setDepth(7);
  }

  update(dt: number, dx: number): void {
    this.time += dt;
    this.sprite.x += dx;
    if (this.spin) this.sprite.angle += this.spin * dt;
    if (this.oscillateAmp) {
      this.sprite.y = this.originY + Math.sin(this.time * this.oscillateSpeed * Math.PI) * this.oscillateAmp;
    }
  }

  isOffscreen(): boolean {
    return this.sprite.x < -120;
  }

  destroy(): void {
    this.sprite.destroy();
  }
}
