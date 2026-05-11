import Phaser from 'phaser';
import { COLORS, STORAGE_KEYS } from '../config/gameConfig';
import { loadNumber } from '../utils/storage';

export interface GameOverData {
  score: number;
  distance: number;
  survivalTime: number;
  gates: number;
  perfectGates: number;
  nearMisses: number;
  maxCombo: number;
  skinIndex: number;
  newBest: boolean;
}

export class GameOverScene extends Phaser.Scene {
  private result!: GameOverData;

  constructor() {
    super({ key: 'GameOver' });
  }

  init(data: GameOverData): void {
    this.result = data;
  }

  create(): void {
    const { width, height } = this.scale;

    this.add.rectangle(0, 0, width, height, 0x000000, 0.6).setOrigin(0, 0);

    this.add
      .text(width / 2, height * 0.16, 'CRASHED', {
        fontFamily: 'Impact, "Arial Black", sans-serif',
        fontSize: '88px',
        color: '#ff4060',
        stroke: '#ffffff',
        strokeThickness: 3,
      })
      .setOrigin(0.5);

    if (this.result.newBest) {
      this.add
        .text(width / 2, height * 0.27, '★ NEW BEST ★', {
          fontFamily: 'Impact, sans-serif',
          fontSize: '32px',
          color: '#ffe066',
        })
        .setOrigin(0.5);
    }

    const bestScore = loadNumber(STORAGE_KEYS.bestScore, 0);
    const lines = [
      ['Final Score', Math.floor(this.result.score).toLocaleString()],
      ['Best Score', Math.floor(bestScore).toLocaleString()],
      ['Distance', `${Math.floor(this.result.distance)} m`],
      ['Survival', `${this.result.survivalTime.toFixed(1)}s`],
      ['Gates', `${this.result.gates}`],
      ['Perfect Gates', `${this.result.perfectGates}`],
      ['Near Misses', `${this.result.nearMisses}`],
      ['Max Combo', `x${this.result.maxCombo.toFixed(1)}`],
    ];

    const colX = width / 2 - 200;
    const colXVal = width / 2 + 200;
    const startY = height * 0.36;
    lines.forEach((row, i) => {
      const y = startY + i * 34;
      this.add
        .text(colX, y, row[0], {
          fontFamily: 'Consolas, monospace',
          fontSize: '22px',
          color: '#a8e9ff',
        })
        .setOrigin(0, 0.5);
      this.add
        .text(colXVal, y, row[1], {
          fontFamily: 'Consolas, monospace',
          fontSize: '22px',
          color: '#ffffff',
        })
        .setOrigin(1, 0.5);
    });

    this.makeButton(width / 2 - 130, height * 0.88, 'RESTART  (R)', () => {
      this.scene.start('Game', { skinIndex: this.result.skinIndex });
    });
    this.makeButton(width / 2 + 130, height * 0.88, 'MENU', () => {
      this.scene.start('MainMenu');
    });

    this.input.keyboard?.on('keydown-R', () =>
      this.scene.start('Game', { skinIndex: this.result.skinIndex })
    );
    this.input.keyboard?.on('keydown-ENTER', () =>
      this.scene.start('Game', { skinIndex: this.result.skinIndex })
    );
    this.input.keyboard?.on('keydown-ESC', () => this.scene.start('MainMenu'));
  }

  private makeButton(x: number, y: number, label: string, onClick: () => void): void {
    const w = 230;
    const h = 56;
    const g = this.add.graphics();
    const draw = (hover: boolean) => {
      g.clear();
      g.fillStyle(hover ? 0x113355 : 0x081a30, 1);
      g.lineStyle(3, COLORS.neonCyan, hover ? 1 : 0.7);
      g.fillRoundedRect(x - w / 2, y - h / 2, w, h, 10);
      g.strokeRoundedRect(x - w / 2, y - h / 2, w, h, 10);
    };
    draw(false);

    const t = this.add
      .text(x, y, label, {
        fontFamily: 'Impact, sans-serif',
        fontSize: '26px',
        color: '#ffffff',
      })
      .setOrigin(0.5);

    const zone = this.add.zone(x, y, w, h).setInteractive({ useHandCursor: true });
    zone.on('pointerover', () => {
      draw(true);
      t.setScale(1.04);
    });
    zone.on('pointerout', () => {
      draw(false);
      t.setScale(1);
    });
    zone.on('pointerup', onClick);
  }
}
