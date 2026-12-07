import Phaser from 'phaser';
import { BootScene } from './scenes/BootScene';
import { GameScene } from './scenes/GameScene';

export const DESIGN_W = 1080;
export const DESIGN_H = 1920;
export const MAX_H = 2340;

function wantedHeight(): number {
  const el = document.getElementById('game')!;
  const w = el.clientWidth || window.innerWidth, h = el.clientHeight || window.innerHeight;
  const ratio = h / Math.max(1, w);
  return Math.round(Math.max(DESIGN_H, Math.min(MAX_H, DESIGN_W * ratio)));
}

export function startGame() {
  const game = new Phaser.Game({
    type: Phaser.AUTO, // WebGL by default, canvas fallback
    parent: 'game',
    backgroundColor: '#1a0204',
    width: DESIGN_W,
    height: wantedHeight(),
    scale: { mode: Phaser.Scale.FIT, autoCenter: Phaser.Scale.CENTER_BOTH },
    render: { antialias: true, powerPreference: 'high-performance' },
    fps: { target: 60 },
    input: { activePointers: 2 },
    audio: { disableWebAudio: false },
    scene: [BootScene, GameScene],
  });
  let t: number | undefined;
  const onResize = () => {
    clearTimeout(t);
    t = window.setTimeout(() => {
      const h = wantedHeight();
      if (Math.abs(h - game.scale.height) > 4) {
        game.scale.setGameSize(DESIGN_W, h);
        game.events.emit('df-relayout');
      }
      game.scale.refresh();
    }, 120);
  };
  window.addEventListener('resize', onResize);
  window.addEventListener('orientationchange', onResize);
  (window as any).__DF_GAME = game;
  return game;
}
