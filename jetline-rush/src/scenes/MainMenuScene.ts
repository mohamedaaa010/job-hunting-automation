import Phaser from 'phaser';
import { COLORS, SKINS, STORAGE_KEYS, WORLD } from '../config/gameConfig';
import { loadBool, loadNumber, saveBool, saveNumber } from '../utils/storage';

export class MainMenuScene extends Phaser.Scene {
  private parallaxStars: Phaser.GameObjects.Group | null = null;
  private muted = false;
  private skinIndex = 0;

  constructor() {
    super({ key: 'MainMenu' });
  }

  create(): void {
    const { width, height } = this.scale;

    this.add
      .rectangle(0, 0, width, height, COLORS.bgTop)
      .setOrigin(0, 0)
      .setAlpha(0.0);

    this.drawBackground();
    this.spawnStars();

    const title = this.add
      .text(width / 2, height * 0.22, 'JETLINE RUSH', {
        fontFamily: 'Impact, "Arial Black", sans-serif',
        fontSize: '92px',
        color: '#ffffff',
        stroke: '#4cf3ff',
        strokeThickness: 6,
      })
      .setOrigin(0.5);
    this.tweens.add({
      targets: title,
      scale: { from: 1, to: 1.04 },
      yoyo: true,
      repeat: -1,
      duration: 1400,
      ease: 'Sine.inOut',
    });

    this.add
      .text(width / 2, height * 0.34, 'Thread the gates. Chain the boost. Do not blink.', {
        fontFamily: 'Segoe UI, sans-serif',
        fontSize: '22px',
        color: '#a8e9ff',
      })
      .setOrigin(0.5);

    const best = loadNumber(STORAGE_KEYS.bestScore, 0);
    const bestDist = loadNumber(STORAGE_KEYS.bestDistance, 0);
    const bestTime = loadNumber(STORAGE_KEYS.bestTime, 0);
    this.add
      .text(
        width / 2,
        height * 0.43,
        `Best  ${Math.floor(best).toLocaleString()}   ·   ${Math.floor(bestDist)} m   ·   ${bestTime.toFixed(1)}s`,
        {
          fontFamily: 'Consolas, monospace',
          fontSize: '20px',
          color: '#ffe066',
        }
      )
      .setOrigin(0.5);

    this.skinIndex = Phaser.Math.Clamp(
      loadNumber(STORAGE_KEYS.skinIndex, 0),
      0,
      SKINS.length - 1
    );
    this.drawSkinSelector(width / 2, height * 0.55, best);

    this.makeButton(width / 2, height * 0.7, 'START  ▶', () => {
      this.scene.start('Game', { skinIndex: this.skinIndex });
    });

    this.add
      .text(
        width / 2,
        height * 0.83,
        'W/↑  S/↓  to fly  ·  SPACE  boost  ·  A/D  dodge  ·  P  pause  ·  R  restart',
        {
          fontFamily: 'Consolas, monospace',
          fontSize: '16px',
          color: '#a8e9ff',
        }
      )
      .setOrigin(0.5);

    this.muted = loadBool(STORAGE_KEYS.muted, false);
    const muteText = this.add
      .text(width - 24, 24, this.muted ? '🔇 sound off' : '🔊 sound on', {
        fontFamily: 'Consolas, monospace',
        fontSize: '16px',
        color: '#a8e9ff',
      })
      .setOrigin(1, 0)
      .setInteractive({ useHandCursor: true });
    muteText.on('pointerup', () => {
      this.muted = !this.muted;
      saveBool(STORAGE_KEYS.muted, this.muted);
      muteText.setText(this.muted ? '🔇 sound off' : '🔊 sound on');
    });

    this.input.keyboard?.once('keydown-ENTER', () =>
      this.scene.start('Game', { skinIndex: this.skinIndex })
    );
    this.input.keyboard?.once('keydown-SPACE', () =>
      this.scene.start('Game', { skinIndex: this.skinIndex })
    );
  }

  override update(_time: number, delta: number): void {
    if (!this.parallaxStars) return;
    const dx = (delta / 1000) * 40;
    this.parallaxStars.children.iterate((child) => {
      const s = child as Phaser.GameObjects.Image;
      s.x -= dx * (s.getData('speed') as number);
      if (s.x < -4) {
        s.x = this.scale.width + 4;
        s.y = Math.random() * this.scale.height;
      }
      return true;
    });
  }

  private drawBackground(): void {
    const { width, height } = this.scale;
    const g = this.add.graphics();
    // Vertical gradient via stacked rects
    const steps = 24;
    for (let i = 0; i < steps; i++) {
      const t = i / (steps - 1);
      const c = Phaser.Display.Color.Interpolate.ColorWithColor(
        Phaser.Display.Color.IntegerToColor(COLORS.bgTop),
        Phaser.Display.Color.IntegerToColor(COLORS.bgBottom),
        steps - 1,
        i
      );
      g.fillStyle(Phaser.Display.Color.GetColor(c.r, c.g, c.b), 1);
      g.fillRect(0, (height / steps) * i, width, height / steps + 1);
      void t;
    }

    // Horizon glow
    g.fillStyle(COLORS.neonCyan, 0.06);
    g.fillCircle(width / 2, height * 0.62, height * 0.55);
  }

  private spawnStars(): void {
    this.parallaxStars = this.add.group();
    for (let i = 0; i < 120; i++) {
      const s = this.add.image(Math.random() * this.scale.width, Math.random() * this.scale.height, 'star');
      s.setAlpha(0.3 + Math.random() * 0.6);
      const speed = 0.4 + Math.random() * 1.6;
      s.setScale(speed);
      s.setData('speed', speed);
      this.parallaxStars.add(s);
    }
  }

  private drawSkinSelector(cx: number, cy: number, bestScore: number): void {
    const spacing = 110;
    const startX = cx - ((SKINS.length - 1) * spacing) / 2;
    SKINS.forEach((skin, idx) => {
      const x = startX + idx * spacing;
      const unlocked = bestScore >= skin.unlockScore;
      const sprite = this.add
        .image(x, cy, 'plane')
        .setTint(unlocked ? skin.color : 0x444c5a)
        .setAlpha(unlocked ? 1 : 0.45)
        .setScale(1.1)
        .setInteractive({ useHandCursor: unlocked });

      const ring = this.add.graphics();
      const drawRing = () => {
        ring.clear();
        if (idx === this.skinIndex) {
          ring.lineStyle(3, COLORS.neonYellow, 1);
          ring.strokeCircle(x, cy, 44);
        }
      };
      drawRing();

      const label = this.add
        .text(x, cy + 38, unlocked ? skin.name : `🔒 ${skin.unlockScore}`, {
          fontFamily: 'Consolas, monospace',
          fontSize: '13px',
          color: unlocked ? '#d6f5ff' : '#7a8aa0',
        })
        .setOrigin(0.5);
      void label;

      if (unlocked) {
        sprite.on('pointerup', () => {
          this.skinIndex = idx;
          saveNumber(STORAGE_KEYS.skinIndex, idx);
          this.children.list.forEach((c) => {
            if (c instanceof Phaser.GameObjects.Graphics && c !== ring) return;
          });
          // Redraw all rings by rebuilding the selector visuals
          drawRing();
          this.events.emit('skin-changed');
        });
        this.events.on('skin-changed', drawRing);
      }
    });
  }

  private makeButton(x: number, y: number, label: string, onClick: () => void): void {
    const w = 320;
    const h = 64;
    const btn = this.add.graphics();
    const draw = (hover: boolean) => {
      btn.clear();
      btn.fillStyle(hover ? 0x113355 : 0x081a30, 1);
      btn.lineStyle(3, COLORS.neonCyan, hover ? 1 : 0.7);
      btn.fillRoundedRect(x - w / 2, y - h / 2, w, h, 12);
      btn.strokeRoundedRect(x - w / 2, y - h / 2, w, h, 12);
    };
    draw(false);

    const text = this.add
      .text(x, y, label, {
        fontFamily: 'Impact, "Arial Black", sans-serif',
        fontSize: '36px',
        color: '#ffffff',
      })
      .setOrigin(0.5);

    const zone = this.add
      .zone(x, y, w, h)
      .setInteractive({ useHandCursor: true });
    zone.on('pointerover', () => {
      draw(true);
      text.setScale(1.04);
    });
    zone.on('pointerout', () => {
      draw(false);
      text.setScale(1);
    });
    zone.on('pointerup', onClick);
  }
}
