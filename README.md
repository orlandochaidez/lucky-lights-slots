# Dragon Fortune 🐉

A premium, flashy **play-money** mobile slot game built with **TypeScript + Phaser 3 + Vite**.
Red-and-gold dragon palace theme, 5×4 reels, 25 paylines, HOLD & WIN coins, Dragon free spins and four progressive jackpots.

> **Play coins only. Not real gambling.** Coins have no cash value and can't be bought, sold, withdrawn or exchanged. No real money, purchases or crypto.

**Play:** https://orlandochaidez.com/arcade/lucky-lights-slots/ (also built into `/docs` here)

## Features
- 5×4 grid, 25 fixed paylines, WILD (reels 2–4), Dragon scatter, Fortune Coins
- **HOLD & WIN**: 6+ coins lock with lightning borders, 3 respins that reset on every new coin, coins collected one by one into the WIN meter, fill all 20 for **GRAND**
- **FREE SPINS**: 3+ Dragons = 8 free spins, all wins ×2, retriggers +5
- **Jackpots** GRAND / MAJOR / MINOR / MINI: bet-scaled seeds, meters that tick up constantly, full jackpot sequence (darken, title explosion, coin shower, lightning, fireworks, fanfare, count-up)
- Win tiers BIG (5×) / MEGA (15×) / EPIC (40×) with scaled effects; tap to skip
- Staggered reel stops, motion blur, anticipation slowdown + glow when a feature is one column away
- Bets 100K → 128M (MAX), start balance 10,000,000, auto spin 10/25/50/100 with STOP, turbo, slam-stop
- Settings (music / SFX volume, turbo, low-FX auto/on/off), paytable, stats, history (with per-spin seeds), achievements, XP & levels, daily free coins every 4 h, demo mode
- Low-FX mode turns on automatically on slow devices (FPS watchdog) or with `prefers-reduced-motion`
- Original art (generated for this game) and original synthesized music/SFX

## Fair, auditable math
- Every spin's whole outcome (reels, Hold & Win respins, free spins, jackpots) is decided by a seeded RNG (`sfc32`, seed = `masterSeed:spinIndex`) **before** the reels animate (`src/engine/slot.ts`).
- The bet is deducted exactly once and the win paid exactly once (`src/engine/state.ts`); the pending result is saved before animation, so a reload or killed tab settles it once.
- All rules and numbers live in one file: `src/engine/config.ts`.

Measured with `npm run sim` (1,000,000 spins, seed `sim-v1`):

| Metric | Result |
|---|---|
| RTP | **103.6%** (other seeds: 102.7–103.1%) |
| Hit rate | **43.0%** of spins pay |
| Hold & Win | **1 in 14.8** spins |
| Free Spins | **1 in 116** spins |
| BIG / MEGA / EPIC per 1000 spins | 60.4 / 8.5 / 1.1 |
| RTP split | lines 24.5%, scatter 2.2%, Hold & Win 68.3%, free spins 8.7% |

## Develop
```bash
npm install
npm run dev        # local dev server
npm test           # vitest: payout math, lines, bonus trigger/respin reset, jackpots, single deduction, storage
npm run sim        # 1,000,000-spin simulation
npm run build      # production build into dist/
```
Debug: `?seed=abc` fixes the master seed; `?force=holdwin|free|jackpot|grand|bigwin` forces the first spin's feature (found by scanning real seeds). `window.__DF` exposes test hooks.

Browser tests (Playwright, Python, run against `dist/`): `tests/e2e_shot.py` (screenshots), `tests/e2e_play.py` (30 tapped spins with a ledger check, 12 rapid taps, forced Hold & Win / Free Spins / jackpot / big win, reload mid-spin, paytable) and `tests/e2e_extras.py` (daily bonus, settings, menus, demo mode, GRAND sequence, landscape/desktop centering).

## Layout
```
src/engine   config, seeded RNG, slot math, game state
src/scenes   Boot (loading, blur/fx textures) and Game
src/reels    masked reel set with blur + anticipation
src/symbols  symbol/coin views
src/bonus    anticipation rules (Hold & Win / Free Spins presentation lives in GameScene)
src/jackpots jackpot meter plaques
src/ui       menus (DOM overlay), text, number formatting
src/audio    music/SFX buses
src/fx       particles, lightning, coin shower, fireworks, rays, shake
src/storage  safe localStorage
tools/       art processing + audio synthesis scripts
tests/       vitest unit tests, simulator, Playwright scripts
docs/        built game (GitHub Pages)
```
