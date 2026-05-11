import { SCROLL, SPAWN } from '../config/gameConfig';

export class DifficultyManager {
  public elapsed = 0;
  public scrollSpeed: number = SCROLL.start;

  reset(): void {
    this.elapsed = 0;
    this.scrollSpeed = SCROLL.start;
  }

  update(dt: number, boosting: boolean): void {
    this.elapsed += dt;
    this.scrollSpeed = Math.min(
      SCROLL.max,
      SCROLL.start + this.elapsed * SCROLL.rampPerSec
    );
    if (boosting) this.scrollSpeed *= 1.0; // boost speed applied at render-time
  }

  // 0 = easy, 1 = max difficulty (~ after 60s)
  difficulty01(): number {
    return Math.min(1, this.elapsed / 60);
  }

  gateInterval(): number {
    const t = this.difficulty01();
    return SPAWN.gateBaseInterval + (SPAWN.gateMinInterval - SPAWN.gateBaseInterval) * t;
  }

  gateGap(): number {
    const t = this.difficulty01();
    return SPAWN.gateGapStart + (SPAWN.gateGapMin - SPAWN.gateGapStart) * t;
  }

  hazardInterval(): number {
    const t = this.difficulty01();
    return SPAWN.hazardBaseInterval + (SPAWN.hazardMinInterval - SPAWN.hazardBaseInterval) * t;
  }

  hazardsAllowed(): boolean {
    return this.elapsed > SPAWN.hazardStartAt;
  }

  missilesAllowed(): boolean {
    return this.elapsed > SPAWN.missileStartAt;
  }
}
