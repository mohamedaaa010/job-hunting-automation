import Phaser from 'phaser';
import { SPAWN, WORLD } from '../config/gameConfig';
import { Gate } from '../entities/Gate';
import { Hazard, HazardKind } from '../entities/Hazard';
import { Missile } from '../entities/Missile';
import { Pickup, PickupKind } from '../entities/Pickup';
import { DifficultyManager } from './DifficultyManager';
import { RNG, pick, randRange } from '../utils/seededRandom';

/**
 * Owns active world objects, tick their motion with the scroll delta,
 * and remove them when offscreen.
 */
export class Spawner {
  public gates: Gate[] = [];
  public hazards: Hazard[] = [];
  public pickups: Pickup[] = [];
  public missiles: Missile[] = [];

  private scene: Phaser.Scene;
  private rng: RNG;
  private gateTimer = 0;
  private hazardTimer: number = SPAWN.hazardBaseInterval;
  private pickupTimer: number = SPAWN.pickupInterval;
  private missileTimer = 6;
  private terrainBand = { top: 60, bottom: 60 };

  onMissileSpawn?: () => void;

  constructor(scene: Phaser.Scene, rng: RNG) {
    this.scene = scene;
    this.rng = rng;
  }

  setTerrainBand(top: number, bottom: number): void {
    this.terrainBand = { top, bottom };
  }

  reset(): void {
    this.gates.forEach((g) => g.destroyAll());
    this.hazards.forEach((h) => h.destroy());
    this.pickups.forEach((p) => p.destroy());
    this.missiles.forEach((m) => m.destroy());
    this.gates = [];
    this.hazards = [];
    this.pickups = [];
    this.missiles = [];
    this.gateTimer = 1.0;
    this.hazardTimer = SPAWN.hazardBaseInterval;
    this.pickupTimer = SPAWN.pickupInterval;
    this.missileTimer = SPAWN.missileInterval;
  }

  update(dt: number, scrollSpeed: number, diff: DifficultyManager, playerY: number): void {
    const dx = -scrollSpeed * dt;

    // Gates
    this.gateTimer -= dt;
    if (this.gateTimer <= 0) {
      this.gateTimer = diff.gateInterval();
      this.spawnGate(diff);
    }

    // Pickups
    this.pickupTimer -= dt;
    if (this.pickupTimer <= 0) {
      this.pickupTimer = SPAWN.pickupInterval * randRange(this.rng, 0.7, 1.3);
      this.spawnPickup();
    }

    // Hazards
    if (diff.hazardsAllowed()) {
      this.hazardTimer -= dt;
      if (this.hazardTimer <= 0) {
        this.hazardTimer = diff.hazardInterval() * randRange(this.rng, 0.8, 1.2);
        this.spawnHazard();
      }
    }

    // Missiles
    if (diff.missilesAllowed()) {
      this.missileTimer -= dt;
      if (this.missileTimer <= 0) {
        this.missileTimer = SPAWN.missileInterval * randRange(this.rng, 0.8, 1.4);
        this.spawnMissile(playerY);
      }
    }

    // Move + cull
    this.gates.forEach((g) => g.advance(dx));
    this.gates = this.gates.filter((g) => {
      if (g.isOffscreen()) {
        g.destroyAll();
        return false;
      }
      return true;
    });

    this.hazards.forEach((h) => h.update(dt, dx));
    this.hazards = this.hazards.filter((h) => {
      if (h.isOffscreen()) {
        h.destroy();
        return false;
      }
      return true;
    });

    this.pickups.forEach((p) => p.update(dt, dx));
    this.pickups = this.pickups.filter((p) => {
      if (p.isOffscreen()) {
        p.destroy();
        return false;
      }
      return true;
    });

    this.missiles.forEach((m) => m.update(dt, playerY, scrollSpeed));
    this.missiles = this.missiles.filter((m) => {
      if (m.isOffscreen() || m.state === 'dead') {
        m.destroy();
        return false;
      }
      return true;
    });
  }

  private spawnGate(diff: DifficultyManager): void {
    const gap = diff.gateGap();
    const top = this.terrainBand.top + 20;
    const bottom = WORLD.height - this.terrainBand.bottom - 20;
    const minCenter = top + gap / 2;
    const maxCenter = bottom - gap / 2;
    if (maxCenter <= minCenter) return;
    const center = randRange(this.rng, minCenter, maxCenter);
    const openTop = center - gap / 2;
    const openBottom = center + gap / 2;
    this.gates.push(new Gate(this.scene, WORLD.width + 40, openTop, openBottom));
  }

  private spawnPickup(): void {
    const kinds: PickupKind[] = ['boost-ring', 'boost-ring', 'fuel-orb'];
    const kind = pick(this.rng, kinds);
    const y = randRange(this.rng, this.terrainBand.top + 60, WORLD.height - this.terrainBand.bottom - 60);
    this.pickups.push(new Pickup(this.scene, WORLD.width + 60, y, kind));
  }

  private spawnHazard(): void {
    const kinds: HazardKind[] = ['mine', 'laser', 'barrier'];
    const kind = pick(this.rng, kinds);
    const y = randRange(this.rng, this.terrainBand.top + 80, WORLD.height - this.terrainBand.bottom - 80);
    this.hazards.push(new Hazard(this.scene, WORLD.width + 80, y, kind));
  }

  private spawnMissile(playerY: number): void {
    const y = playerY + randRange(this.rng, -80, 80);
    this.missiles.push(new Missile(this.scene, Phaser.Math.Clamp(y, 80, WORLD.height - 80)));
    this.onMissileSpawn?.();
  }
}
