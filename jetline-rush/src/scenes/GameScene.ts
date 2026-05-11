import Phaser from 'phaser';
import { COLORS, PLAYER, SKINS, STORAGE_KEYS, WORLD } from '../config/gameConfig';
import { PlayerPlane } from '../entities/PlayerPlane';
import { Gate } from '../entities/Gate';
import { Hazard } from '../entities/Hazard';
import { Missile } from '../entities/Missile';
import { Pickup } from '../entities/Pickup';
import { DifficultyManager } from '../systems/DifficultyManager';
import { Spawner } from '../systems/Spawner';
import { ScoreManager, ScorePopup } from '../systems/ScoreManager';
import { InputManager } from '../systems/InputManager';
import { EffectsManager } from '../systems/EffectsManager';
import { AudioManager } from '../systems/AudioManager';
import { mulberry32 } from '../utils/seededRandom';
import { loadNumber, maxOf } from '../utils/storage';

interface GameSceneData {
  skinIndex?: number;
}

export class GameScene extends Phaser.Scene {
  private player!: PlayerPlane;
  private input2!: InputManager;
  private score!: ScoreManager;
  private effects!: EffectsManager;
  private audio!: AudioManager;
  private difficulty!: DifficultyManager;
  private spawner!: Spawner;

  private terrainGraphics!: Phaser.GameObjects.Graphics;
  private bgGraphics!: Phaser.GameObjects.Graphics;
  private trailEmitter!: Phaser.GameObjects.Particles.ParticleEmitter;
  private starGroup!: Phaser.GameObjects.Group;

  // HUD
  private hudScore!: Phaser.GameObjects.Text;
  private hudBest!: Phaser.GameObjects.Text;
  private hudCombo!: Phaser.GameObjects.Text;
  private hudDistance!: Phaser.GameObjects.Text;
  private hudSpeedBar!: Phaser.GameObjects.Graphics;
  private hudBoostBar!: Phaser.GameObjects.Graphics;
  private hudPauseLabel!: Phaser.GameObjects.Text;
  private hudWarning!: Phaser.GameObjects.Text;
  private hudMute!: Phaser.GameObjects.Text;

  private paused = false;
  private gameOver = false;
  private bestScore = 0;
  private warningTimer = 0;
  private skinIndex = 0;

  // Terrain band height (top and bottom)
  private terrainTop = 60;
  private terrainBottom = 60;
  private terrainTime = 0;

  constructor() {
    super({ key: 'Game' });
  }

  init(data: GameSceneData): void {
    this.skinIndex = data?.skinIndex ?? loadNumber(STORAGE_KEYS.skinIndex, 0);
  }

  create(): void {
    this.gameOver = false;
    this.paused = false;
    this.warningTimer = 0;
    this.bestScore = loadNumber(STORAGE_KEYS.bestScore, 0);

    this.drawBackground();
    this.spawnStars();

    this.terrainGraphics = this.add.graphics().setDepth(5);

    this.audio = new AudioManager();
    this.score = new ScoreManager();
    this.difficulty = new DifficultyManager();
    this.input2 = new InputManager(this);
    this.effects = new EffectsManager(this);

    // Trail
    this.trailEmitter = this.add
      .particles(0, 0, 'particle', {
        lifespan: 380,
        speed: { min: 30, max: 90 },
        speedX: { min: -120, max: -60 },
        scale: { start: 0.9, end: 0 },
        alpha: { start: 0.7, end: 0 },
        frequency: 18,
        blendMode: Phaser.BlendModes.ADD,
        emitting: true,
      })
      .setDepth(18);

    this.player = new PlayerPlane(this, this.skinIndex);
    this.player.attachTrail(this.trailEmitter);
    this.trailEmitter.startFollow(this.player, -22, 0);

    const seed = Date.now();
    this.spawner = new Spawner(this, mulberry32(seed));
    this.spawner.setTerrainBand(this.terrainTop, this.terrainBottom);
    this.spawner.onMissileSpawn = () => {
      this.warningTimer = 1.0;
      this.audio.playWarning();
    };

    this.buildHud();

    this.score.emitter.on('popup', (p: ScorePopup) => {
      this.effects.popupText(p.x, p.y, p.text, p.color);
    });
    this.score.emitter.on('combo-break', () => {
      this.effects.popupText(this.player.x + 30, this.player.y - 30, 'COMBO LOST', '#ff88aa');
    });

    // Resume context on first input
    this.input.once('pointerdown', () => this.audio.ensure());
    this.input.keyboard?.once('keydown', () => this.audio.ensure());

    // Crash debug — none
  }

  override update(time: number, deltaMs: number): void {
    const dt = Math.min(0.05, deltaMs / 1000);

    if (this.input2.consumePauseJustPressed() && !this.gameOver) {
      this.paused = !this.paused;
      this.hudPauseLabel.setVisible(this.paused);
    }
    if (this.paused || this.gameOver) return;

    // Difficulty / scroll
    this.difficulty.update(dt, this.player.boosting);
    const scrollSpeed =
      this.difficulty.scrollSpeed * (this.player.boosting ? PLAYER.boostMult : 1);

    // Input → player
    const v = this.input2.verticalAxis();
    const boost = this.input2.boosting() && this.player.energy > 0;
    this.player.applyInput(v, boost, dt);

    if (this.input2.consumeDodgeLeftJustPressed()) this.player.triggerDodge(-1);
    if (this.input2.consumeDodgeRightJustPressed()) this.player.triggerDodge(1);

    if (this.player.boosting !== this.effectsBoostState) {
      this.effects.setBoostActive(this.player.boosting);
      if (this.player.boosting) {
        this.audio.playBoost();
        this.cameras.main.shake(80, 0.004);
      }
      this.effectsBoostState = this.player.boosting;
    }

    // Background scroll
    this.scrollBackground(dt, scrollSpeed);

    // Terrain band (narrow with difficulty)
    const t = this.difficulty.difficulty01();
    this.terrainTop = 60 + t * 50;
    this.terrainBottom = 60 + t * 50;
    this.spawner.setTerrainBand(this.terrainTop, this.terrainBottom);
    this.drawTerrain(dt, scrollSpeed);

    // Spawner
    this.spawner.update(dt, scrollSpeed, this.difficulty, this.player.y);

    // Collisions / scoring
    this.processGates();
    this.processPickups();
    this.processHazards();
    this.processMissiles();
    this.processTerrainCollision();

    // Score tick
    this.score.tick(dt, scrollSpeed);

    // HUD
    this.updateHud(scrollSpeed);

    // Warning indicator
    if (this.warningTimer > 0) {
      this.warningTimer -= dt;
      this.hudWarning.setVisible(true);
      this.hudWarning.setAlpha(0.4 + 0.6 * Math.abs(Math.sin(time * 0.02)));
    } else {
      this.hudWarning.setVisible(false);
    }
  }

  private effectsBoostState = false;

  private drawBackground(): void {
    const { width, height } = this.scale;
    this.bgGraphics = this.add.graphics().setDepth(-10);
    const steps = 18;
    for (let i = 0; i < steps; i++) {
      const c = Phaser.Display.Color.Interpolate.ColorWithColor(
        Phaser.Display.Color.IntegerToColor(COLORS.bgTop),
        Phaser.Display.Color.IntegerToColor(COLORS.bgBottom),
        steps - 1,
        i
      );
      this.bgGraphics.fillStyle(Phaser.Display.Color.GetColor(c.r, c.g, c.b), 1);
      this.bgGraphics.fillRect(0, (height / steps) * i, width, height / steps + 1);
    }
    this.bgGraphics.fillStyle(COLORS.neonCyan, 0.05);
    this.bgGraphics.fillCircle(width * 0.5, height * 0.55, height * 0.6);
  }

  private spawnStars(): void {
    this.starGroup = this.add.group();
    for (let i = 0; i < 90; i++) {
      const star = this.add.image(
        Math.random() * this.scale.width,
        Math.random() * this.scale.height,
        'star'
      );
      const speed = 0.3 + Math.random() * 2.4;
      star.setAlpha(0.25 + Math.random() * 0.7);
      star.setScale(speed * 0.8);
      star.setData('speed', speed);
      star.setDepth(-5);
      this.starGroup.add(star);
    }
  }

  private scrollBackground(dt: number, scrollSpeed: number): void {
    this.starGroup.children.iterate((c) => {
      const s = c as Phaser.GameObjects.Image;
      s.x -= scrollSpeed * dt * 0.15 * (s.getData('speed') as number);
      if (s.x < -4) {
        s.x = this.scale.width + 4;
        s.y = Math.random() * this.scale.height;
      }
      return true;
    });
  }

  private drawTerrain(dt: number, scrollSpeed: number): void {
    this.terrainTime += dt * scrollSpeed * 0.002;
    const g = this.terrainGraphics;
    g.clear();
    g.fillStyle(COLORS.terrain, 1);
    // Top strip with subtle wave
    g.beginPath();
    g.moveTo(0, 0);
    for (let x = 0; x <= this.scale.width; x += 16) {
      const wave = Math.sin(x * 0.015 + this.terrainTime) * 10 + Math.sin(x * 0.04 + this.terrainTime * 1.7) * 6;
      g.lineTo(x, this.terrainTop + wave);
    }
    g.lineTo(this.scale.width, 0);
    g.closePath();
    g.fillPath();
    // Bottom strip
    g.beginPath();
    g.moveTo(0, this.scale.height);
    for (let x = 0; x <= this.scale.width; x += 16) {
      const wave = Math.sin(x * 0.015 + this.terrainTime * 1.1) * 10 + Math.sin(x * 0.05 + this.terrainTime * 1.3) * 6;
      g.lineTo(x, this.scale.height - this.terrainBottom + wave);
    }
    g.lineTo(this.scale.width, this.scale.height);
    g.closePath();
    g.fillPath();
    // Neon edges
    g.lineStyle(2, COLORS.terrainEdge, 0.8);
    g.beginPath();
    for (let x = 0; x <= this.scale.width; x += 16) {
      const wave = Math.sin(x * 0.015 + this.terrainTime) * 10 + Math.sin(x * 0.04 + this.terrainTime * 1.7) * 6;
      if (x === 0) g.moveTo(x, this.terrainTop + wave);
      else g.lineTo(x, this.terrainTop + wave);
    }
    g.strokePath();
    g.beginPath();
    for (let x = 0; x <= this.scale.width; x += 16) {
      const wave = Math.sin(x * 0.015 + this.terrainTime * 1.1) * 10 + Math.sin(x * 0.05 + this.terrainTime * 1.3) * 6;
      if (x === 0) g.moveTo(x, this.scale.height - this.terrainBottom + wave);
      else g.lineTo(x, this.scale.height - this.terrainBottom + wave);
    }
    g.strokePath();
  }

  private processGates(): void {
    const px = this.player.x;
    const py = this.player.y;
    for (const gate of this.spawner.gates) {
      // Crash on posts (AABB to player circle)
      if (this.overlapsBody(gate.topPost) || this.overlapsBody(gate.bottomPost)) {
        this.crash('terrain');
        return;
      }
      // Award on pass
      if (!gate.scored && gate.topPost.x < px - 4) {
        gate.scored = true;
        // Was the plane inside the opening?
        if (py > gate.openTop && py < gate.openBottom) {
          const center = (gate.openTop + gate.openBottom) / 2;
          const halfBand = Math.max(15, (gate.openBottom - gate.openTop) * 0.11);
          const perfect = Math.abs(py - center) < halfBand;
          if (perfect) {
            this.score.award('perfect', gate.gateX + 20, py - 40);
            this.audio.playPerfect();
            this.effects.flashScreen(COLORS.neonYellow, 0.35, 220);
            this.effects.burstAt(gate.gateX, center, COLORS.neonYellow, 24);
            this.cameras.main.shake(120, 0.004);
          } else {
            this.score.award('gate', gate.gateX + 20, py - 40);
            this.audio.playGate();
            this.effects.burstAt(gate.gateX, py, COLORS.neonCyan, 10);
          }
          // Near miss bonus if close to a post
          const distTop = py - gate.openTop;
          const distBot = gate.openBottom - py;
          if (distTop < 24 || distBot < 24) {
            this.score.award('nearMiss', gate.gateX + 20, py + 30);
          }
        } else {
          this.score.resetCombo();
        }
      }
    }
  }

  private processPickups(): void {
    const remaining: Pickup[] = [];
    for (const pickup of this.spawner.pickups) {
      if (this.overlapsBody(pickup.sprite)) {
        if (pickup.kind === 'boost-ring') {
          this.player.refillEnergy(60);
          this.score.award('ring', pickup.sprite.x, pickup.sprite.y - 40);
          this.audio.playRing();
          this.effects.burstAt(pickup.sprite.x, pickup.sprite.y, COLORS.neonYellow, 18);
          this.cameras.main.shake(60, 0.002);
        } else {
          this.player.refillEnergy(35);
          this.score.award('fuel', pickup.sprite.x, pickup.sprite.y - 30);
          this.audio.playRing();
          this.effects.burstAt(pickup.sprite.x, pickup.sprite.y, COLORS.neonGreen, 12);
        }
        pickup.destroy();
      } else {
        remaining.push(pickup);
      }
    }
    this.spawner.pickups = remaining;
  }

  private processHazards(): void {
    for (const haz of this.spawner.hazards) {
      if (this.overlapsBody(haz.sprite)) {
        this.crash('hazard');
        return;
      }
    }
  }

  private processMissiles(): void {
    for (const m of this.spawner.missiles) {
      if (m.state !== 'flying') continue;
      if (this.overlapsBody(m.sprite)) {
        this.crash('missile');
        return;
      }
    }
  }

  private processTerrainCollision(): void {
    const py = this.player.y;
    if (py < this.terrainTop + 6 || py > this.scale.height - this.terrainBottom - 6) {
      this.crash('terrain');
    }
  }

  private overlapsBody(target: Phaser.GameObjects.GameObject & { x: number; y: number; width?: number; height?: number; displayWidth?: number; displayHeight?: number }): boolean {
    // Simple circle-rect overlap with the player's hit radius
    const px = this.player.x;
    const py = this.player.y;
    const tw = (target.displayWidth ?? target.width ?? 20);
    const th = (target.displayHeight ?? target.height ?? 20);
    const halfW = tw / 2;
    const halfH = th / 2;
    const closestX = Phaser.Math.Clamp(px, target.x - halfW, target.x + halfW);
    const closestY = Phaser.Math.Clamp(py, target.y - halfH, target.y + halfH);
    const dx = px - closestX;
    const dy = py - closestY;
    return dx * dx + dy * dy < PLAYER.hitRadius * PLAYER.hitRadius;
  }

  private crash(_cause: string): void {
    if (this.gameOver) return;
    this.gameOver = true;
    this.player.kill();
    this.audio.playCrash();
    this.effects.flashScreen(0xff4060, 0.7, 280);
    this.effects.shake(360, 0.02);
    this.effects.burstAt(this.player.x, this.player.y, COLORS.warningRed, 40);
    this.effects.burstAt(this.player.x, this.player.y, COLORS.neonYellow, 24);
    this.effects.setBoostActive(false);
    this.trailEmitter.emitting = false;

    const finalScore = Math.floor(this.score.score);
    const prevBest = loadNumber(STORAGE_KEYS.bestScore, 0);
    maxOf(STORAGE_KEYS.bestScore, finalScore);
    maxOf(STORAGE_KEYS.bestDistance, Math.floor(this.score.distance));
    maxOf(STORAGE_KEYS.bestTime, this.score.survivalTime);

    this.time.delayedCall(700, () => {
      this.scene.start('GameOver', {
        score: finalScore,
        distance: this.score.distance,
        survivalTime: this.score.survivalTime,
        gates: this.score.gates,
        perfectGates: this.score.perfectGates,
        nearMisses: this.score.nearMisses,
        maxCombo: this.score.maxCombo,
        skinIndex: this.skinIndex,
        newBest: finalScore > prevBest,
      });
    });
  }

  private buildHud(): void {
    const pad = 20;
    const hudStyle = {
      fontFamily: 'Consolas, monospace',
      fontSize: '22px',
      color: '#ffffff',
    } as Phaser.Types.GameObjects.Text.TextStyle;

    this.hudScore = this.add.text(pad, pad, 'Score 0', hudStyle).setDepth(50);
    this.hudBest = this.add
      .text(pad, pad + 28, `Best  ${Math.floor(this.bestScore)}`, {
        ...hudStyle,
        fontSize: '16px',
        color: '#a8e9ff',
      })
      .setDepth(50);
    this.hudCombo = this.add
      .text(WORLD.width / 2, pad, 'x1.0', {
        ...hudStyle,
        fontSize: '34px',
        color: '#ffe066',
      })
      .setOrigin(0.5, 0)
      .setDepth(50);
    this.hudDistance = this.add
      .text(WORLD.width - pad, pad, '0 m', {
        ...hudStyle,
        fontSize: '20px',
        color: '#a8e9ff',
      })
      .setOrigin(1, 0)
      .setDepth(50);

    this.hudSpeedBar = this.add.graphics().setDepth(50);
    this.hudBoostBar = this.add.graphics().setDepth(50);

    this.hudPauseLabel = this.add
      .text(WORLD.width / 2, WORLD.height / 2, 'PAUSED', {
        fontFamily: 'Impact, sans-serif',
        fontSize: '64px',
        color: '#ffffff',
        stroke: '#000',
        strokeThickness: 4,
      })
      .setOrigin(0.5)
      .setDepth(60)
      .setVisible(false);

    this.hudWarning = this.add
      .text(WORLD.width - 30, WORLD.height / 2, '⚠ INCOMING', {
        fontFamily: 'Impact, sans-serif',
        fontSize: '22px',
        color: '#ff4060',
        stroke: '#000',
        strokeThickness: 3,
      })
      .setOrigin(1, 0.5)
      .setDepth(50)
      .setVisible(false);

    this.hudMute = this.add
      .text(WORLD.width - pad, WORLD.height - pad, '🔊', {
        fontFamily: 'sans-serif',
        fontSize: '22px',
        color: '#a8e9ff',
      })
      .setOrigin(1, 1)
      .setDepth(50)
      .setInteractive({ useHandCursor: true });
    this.hudMute.on('pointerup', () => {
      const muted = this.audio.toggleMuted();
      this.hudMute.setText(muted ? '🔇' : '🔊');
    });
    this.hudMute.setText(this.audio.isMuted() ? '🔇' : '🔊');
  }

  private updateHud(scrollSpeed: number): void {
    this.hudScore.setText(`Score ${Math.floor(this.score.score).toLocaleString()}`);
    this.hudBest.setText(
      `Best  ${Math.floor(Math.max(this.bestScore, this.score.score)).toLocaleString()}`
    );
    this.hudCombo.setText(`x${this.score.combo.toFixed(1)}`);
    this.hudDistance.setText(`${Math.floor(this.score.distance)} m`);

    const pad = 20;
    const barW = 220;
    const barH = 12;

    // Speed bar (bottom-left)
    const sp = Phaser.Math.Clamp(
      (scrollSpeed - 320) / (820 - 320),
      0,
      1
    );
    this.hudSpeedBar.clear();
    this.hudSpeedBar.fillStyle(0x0a1a30, 0.7);
    this.hudSpeedBar.fillRoundedRect(pad, WORLD.height - pad - barH, barW, barH, 4);
    this.hudSpeedBar.fillStyle(COLORS.neonCyan, 1);
    this.hudSpeedBar.fillRoundedRect(pad, WORLD.height - pad - barH, barW * sp, barH, 4);

    // Boost bar (just above speed bar)
    const bp = this.player.energy / PLAYER.maxEnergy;
    this.hudBoostBar.clear();
    this.hudBoostBar.fillStyle(0x0a1a30, 0.7);
    this.hudBoostBar.fillRoundedRect(pad, WORLD.height - pad - barH * 2 - 6, barW, barH, 4);
    this.hudBoostBar.fillStyle(
      this.player.boosting ? COLORS.neonYellow : COLORS.neonGreen,
      1
    );
    this.hudBoostBar.fillRoundedRect(
      pad,
      WORLD.height - pad - barH * 2 - 6,
      barW * bp,
      barH,
      4
    );
  }

  // Silence unused-import lints when not used directly
  private _refTypes(): (Gate | Hazard | Missile)[] {
    void SKINS;
    return [];
  }
}
