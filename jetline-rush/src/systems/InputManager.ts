import Phaser from 'phaser';

interface KeyMap {
  up: Phaser.Input.Keyboard.Key;
  upAlt: Phaser.Input.Keyboard.Key;
  down: Phaser.Input.Keyboard.Key;
  downAlt: Phaser.Input.Keyboard.Key;
  left: Phaser.Input.Keyboard.Key;
  leftAlt: Phaser.Input.Keyboard.Key;
  right: Phaser.Input.Keyboard.Key;
  rightAlt: Phaser.Input.Keyboard.Key;
  boost: Phaser.Input.Keyboard.Key;
  pause: Phaser.Input.Keyboard.Key;
  esc: Phaser.Input.Keyboard.Key;
}

export class InputManager {
  private keys?: KeyMap;
  private pointerActive = false;
  private pointerVertical = 0;
  private pointerBoost = false;
  private pauseJustPressed = false;
  private dodgeLeftJustPressed = false;
  private dodgeRightJustPressed = false;
  private scene: Phaser.Scene;

  constructor(scene: Phaser.Scene) {
    this.scene = scene;
    if (scene.input.keyboard) {
      this.keys = {
        up: scene.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.UP),
        upAlt: scene.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.W),
        down: scene.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.DOWN),
        downAlt: scene.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.S),
        left: scene.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.LEFT),
        leftAlt: scene.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.A),
        right: scene.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.RIGHT),
        rightAlt: scene.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.D),
        boost: scene.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.SPACE),
        pause: scene.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.P),
        esc: scene.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.ESC),
      };
      scene.input.keyboard.on('keydown-P', () => (this.pauseJustPressed = true));
      scene.input.keyboard.on('keydown-ESC', () => (this.pauseJustPressed = true));
      scene.input.keyboard.on('keydown-A', () => (this.dodgeLeftJustPressed = true));
      scene.input.keyboard.on('keydown-LEFT', () => (this.dodgeLeftJustPressed = true));
      scene.input.keyboard.on('keydown-D', () => (this.dodgeRightJustPressed = true));
      scene.input.keyboard.on('keydown-RIGHT', () => (this.dodgeRightJustPressed = true));
    }

    scene.input.on('pointerdown', this.handlePointer, this);
    scene.input.on('pointermove', this.handlePointer, this);
    scene.input.on('pointerup', () => {
      this.pointerActive = false;
      this.pointerVertical = 0;
      this.pointerBoost = false;
    });
  }

  private handlePointer(pointer: Phaser.Input.Pointer): void {
    if (!pointer.isDown) return;
    this.pointerActive = true;
    const half = this.scene.scale.height / 2;
    // Upper half → up, lower half → down
    this.pointerVertical = pointer.y < half ? -1 : 1;
    // Right edge ~ 15% acts as boost
    this.pointerBoost = pointer.x > this.scene.scale.width * 0.85;
  }

  verticalAxis(): number {
    if (!this.keys) return this.pointerActive ? this.pointerVertical : 0;
    let v = 0;
    if (this.keys.up.isDown || this.keys.upAlt.isDown) v -= 1;
    if (this.keys.down.isDown || this.keys.downAlt.isDown) v += 1;
    if (v === 0 && this.pointerActive) v = this.pointerVertical;
    return v;
  }

  boosting(): boolean {
    if (this.keys?.boost.isDown) return true;
    return this.pointerBoost;
  }

  consumePauseJustPressed(): boolean {
    const v = this.pauseJustPressed;
    this.pauseJustPressed = false;
    return v;
  }

  consumeDodgeLeftJustPressed(): boolean {
    const v = this.dodgeLeftJustPressed;
    this.dodgeLeftJustPressed = false;
    return v;
  }

  consumeDodgeRightJustPressed(): boolean {
    const v = this.dodgeRightJustPressed;
    this.dodgeRightJustPressed = false;
    return v;
  }
}
