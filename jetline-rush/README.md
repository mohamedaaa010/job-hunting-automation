# Jetline Rush

A neon side-scrolling RC stunt-plane arcade survival game.
You pilot a tiny aggressive plane through a glowing canyon, threading gates, dodging mines, lasers, missiles, and chaining boost rings for ever-bigger combos. Crash and try again. One more try.

Built with **Phaser 3 + TypeScript + Vite**. No assets, no backend, no fuss — everything visual is generated at boot, everything audible is synthesized via WebAudio.

## Controls

| Action      | Keyboard          | Mouse / Touch                       |
|-------------|-------------------|-------------------------------------|
| Pitch up    | `W` or `↑`        | Press / drag on **upper** half      |
| Pitch down  | `S` or `↓`        | Press / drag on **lower** half      |
| Boost       | `Space` (hold)    | Press right ~15 % of canvas         |
| Dodge left  | `A` or `←`        | —                                   |
| Dodge right | `D` or `→`        | —                                   |
| Pause       | `P` or `Esc`      | —                                   |
| Restart     | `R` (on game over)| Click **Restart**                   |

Mute toggle is in the top-right of the menu and bottom-right of the HUD.

## How to play

- Fly through the **cyan gates**. Center the gate for a **★ Perfect** bonus and a flash.
- Skim a post to pick up a **near-miss** bonus.
- Grab **yellow boost rings** for big points and a speed pulse — they also refill your boost energy.
- Grab **green orbs** for a quick energy top-up.
- Hold **Space** to boost; it drains your energy bar.
- Don't touch the canyon, lasers, mines, rotating barriers, or missiles.
- After ~25s, missiles start locking on — watch the chevron and dodge.
- Difficulty ramps for ~60s. Speed up, gates narrow, hazards thicken.

Your **Best Score**, **Best Distance**, **Best Time**, **mute preference**, and **selected plane skin** persist in `localStorage` between sessions. New plane skins unlock at score thresholds shown on the menu.

## Install

```bash
cd jetline-rush
npm install
```

## Run locally

```bash
npm run dev
```

Then open the printed URL (default: <http://localhost:5173>).

## Build

```bash
npm run build        # type-checks then builds to ./dist
npm run preview      # serve the production build
```

## Type-check only

```bash
npm run typecheck
```

## Project layout

```
src/
  main.ts                     # Phaser.Game bootstrap
  styles.css                  # Page shell
  config/gameConfig.ts        # All tuning constants
  scenes/
    BootScene.ts              # Generates procedural textures
    MainMenuScene.ts          # Title, skins, mute, best score
    GameScene.ts              # Core loop, HUD, collisions
    GameOverScene.ts          # Stats, restart, menu
  entities/
    PlayerPlane.ts            # Movement + rotation + trail
    Gate.ts                   # Top/bottom posts + pass / perfect sensors
    Hazard.ts                 # Mines, laser bars, rotating barriers
    Missile.ts                # Lock-on warning + flight
    Pickup.ts                 # Boost ring + fuel orb
  systems/
    DifficultyManager.ts      # Time-based speed/gap ramp
    Spawner.ts                # Spawns + culls active world objects
    ScoreManager.ts           # Score, combo, floating popups
    InputManager.ts           # Keyboard + pointer/touch unified
    EffectsManager.ts         # Particles, flash, shake, popups
    AudioManager.ts           # WebAudio synth + mute persistence
  utils/
    seededRandom.ts           # mulberry32 PRNG
    storage.ts                # localStorage wrapper
```

## Known limitations

- **No lint config** — the project ships with `tsc --noEmit` as the only static check (`npm run typecheck`). Add ESLint later if you want enforced style.
- **Ghost replay** is not yet implemented. The data plumbing is intentionally not wired up to keep the MVP small; the seed/score persistence layer is ready to receive it.
- **Touch controls** are functional (top/bottom half + right-edge boost) but not extensively tuned. A virtual stick would feel better on mobile.
- The production bundle is a single ~1.5 MB JS chunk dominated by Phaser. Code-splitting Phaser is possible but not worth it for a single-page arcade game.
- WebAudio context is created on the first user gesture to satisfy browser autoplay rules — if you start the run and immediately crash with no input, sounds stay silent. As soon as you click or press a key once, audio works for the rest of the session.

## Next recommended improvements

1. **Ghost replay** — sample player `{x, y, t}` 10×/s; store best run; render a transparent ghost on the next attempt.
2. **More hazard variety** — moving lasers, expanding rings, ferry barges to fly through.
3. **More plane skins + trail effects** — keyed off existing `SKINS` config.
4. **Daily seed UI** — the `dailySeed()` helper already exists in `utils/seededRandom.ts`; surface a "Daily Run" button on the menu.
5. **Mobile virtual stick + boost button** for proper phone play.
6. **Optional static leaderboard** via a free JSON-hosting service or GitHub Gist.
