export const WORLD = {
  width: 1280,
  height: 720,
  playerX: 320,
} as const;

export const COLORS = {
  bgTop: 0x07112a,
  bgBottom: 0x010206,
  neonCyan: 0x4cf3ff,
  neonMagenta: 0xff3df0,
  neonGreen: 0x6dff9d,
  neonYellow: 0xffe066,
  warningRed: 0xff4060,
  terrain: 0x0a2240,
  terrainEdge: 0x55e0ff,
  ghost: 0xffffff,
} as const;

export const PLAYER = {
  accel: 1100,
  damping: 0.86,
  maxVy: 520,
  rotationFactor: 0.12,
  startEnergy: 100,
  maxEnergy: 100,
  boostDrain: 38,
  energyRefill: 6,
  boostMult: 1.65,
  hitRadius: 14,
} as const;

export const SCROLL = {
  start: 360,
  max: 820,
  rampPerSec: 9,
} as const;

export const SCORE = {
  distancePerPx: 0.07,
  gatePass: 100,
  perfectGate: 250,
  nearMiss: 50,
  boostRing: 150,
  comboStep: 0.1,
  comboMax: 5,
} as const;

export const SPAWN = {
  gateBaseInterval: 1.1,
  gateMinInterval: 0.55,
  gateGapStart: 320,
  gateGapMin: 180,
  hazardStartAt: 12,
  hazardBaseInterval: 4.5,
  hazardMinInterval: 1.8,
  pickupInterval: 6,
  missileStartAt: 25,
  missileInterval: 9,
} as const;

export const STORAGE_KEYS = {
  bestScore: 'jr.bestScore',
  bestDistance: 'jr.bestDistance',
  bestTime: 'jr.bestTime',
  muted: 'jr.muted',
  skinIndex: 'jr.skinIndex',
  bestPath: 'jr.bestPath',
} as const;

export const SKINS: ReadonlyArray<{
  name: string;
  color: number;
  trail: number;
  unlockScore: number;
}> = [
  { name: 'Cyan Dart', color: 0x4cf3ff, trail: 0x66e0ff, unlockScore: 0 },
  { name: 'Magenta Strike', color: 0xff3df0, trail: 0xff88ff, unlockScore: 5000 },
  { name: 'Lime Bolt', color: 0x6dff9d, trail: 0xb6ffa0, unlockScore: 15000 },
  { name: 'Solar Flare', color: 0xffe066, trail: 0xffaa33, unlockScore: 30000 },
];
