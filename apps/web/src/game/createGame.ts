import Phaser from 'phaser';
import { WorldScene, type WorldSceneCallbacks } from './WorldScene.js';

export interface WorldController {
  game: Phaser.Game;
  scene: WorldScene;
}

export function createWorldGame(
  parent: HTMLElement,
  callbacks: WorldSceneCallbacks,
): WorldController {
  const scene = new WorldScene(callbacks);

  const game = new Phaser.Game({
    type: Phaser.AUTO,
    parent,
    width: parent.clientWidth || window.innerWidth,
    height: parent.clientHeight || window.innerHeight,
    backgroundColor: '#1e293b',
    pixelArt: true,
    antialias: false,
    roundPixels: true,
    scale: {
      mode: Phaser.Scale.RESIZE,
      autoCenter: Phaser.Scale.CENTER_BOTH,
    },
    scene: [scene],
  });

  return { game, scene };
}
