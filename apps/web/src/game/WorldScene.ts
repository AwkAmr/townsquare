import Phaser from 'phaser';
import {
  AVATAR_ROSTER,
  MAP_HEIGHT_TILES,
  MAP_INTERACTABLES,
  MAP_WIDTH_TILES,
  MAP_ZONES,
  TILE_SIZE,
  findNearbyInteractable,
  findZoneAtTile,
  getBiomeAtTile,
  type BiomeId,
  type Direction,
  type MapInteractable,
  type MapZone,
} from '@townsquare/shared';

export interface WorldHudSnapshot {
  biome: BiomeId;
  zone: MapZone | null;
  nearbyInteractable: MapInteractable | null;
  tileX: number;
  tileY: number;
  ghostWalk: boolean;
  avatarId: string;
}

export interface WorldSceneCallbacks {
  onHudChange: (snapshot: WorldHudSnapshot) => void;
}

const TILESET_KEYS = [
  'floor',
  'water',
  'nature',
  'house',
  'elements',
  'floor_detail',
  'interior_floor',
  'interior_wall',
] as const;

const MOVE_SPEED_PX = 96; // 6 tiles/sec at 16px per tile

// Ninja Adventure SpriteSheet layout: 4 columns (down=0, up=1, left=2, right=3), 4 walk rows (0..3)
const DIR_COL: Record<Direction, number> = {
  down: 0,
  up: 1,
  left: 2,
  right: 3,
};

export class WorldScene extends Phaser.Scene {
  private callbacks: WorldSceneCallbacks;
  private collisionLayer: Phaser.Tilemaps.TilemapLayer | null = null;
  private player!: Phaser.GameObjects.Sprite;
  private playerShadow!: Phaser.GameObjects.Ellipse;
  private cursors!: Phaser.Types.Input.Keyboard.CursorKeys;
  private wasd!: {
    up: Phaser.Input.Keyboard.Key;
    down: Phaser.Input.Keyboard.Key;
    left: Phaser.Input.Keyboard.Key;
    right: Phaser.Input.Keyboard.Key;
    ghost: Phaser.Input.Keyboard.Key;
  };
  private facing: Direction = 'down';
  private avatarId: string = AVATAR_ROSTER[0].id;
  private ghostWalk = false;
  private lastHudKey = '';
  private zoneGraphics!: Phaser.GameObjects.Graphics;
  private activeZoneId: string | null = null;

  constructor(callbacks: WorldSceneCallbacks) {
    super('world');
    this.callbacks = callbacks;
  }

  preload() {
    this.load.tilemapTiledJSON('coastal-town', '/assets/maps/coastal-town.json');
    for (const key of TILESET_KEYS) {
      this.load.image(key, `/assets/tilesets/${key}.png`);
    }
    for (const avatar of AVATAR_ROSTER) {
      this.load.spritesheet(`avatar-${avatar.id}`, `/assets/avatars/${avatar.id}.png`, {
        frameWidth: TILE_SIZE,
        frameHeight: TILE_SIZE,
      });
    }
  }

  create() {
    const map = this.make.tilemap({ key: 'coastal-town' });
    const tilesets: Phaser.Tilemaps.Tileset[] = [];
    for (const key of TILESET_KEYS) {
      const ts = map.addTilesetImage(key, key, TILE_SIZE, TILE_SIZE, 0, 0);
      if (!ts) {
        throw new Error(`Failed to bind tileset "${key}" for coastal-town map`);
      }
      tilesets.push(ts);
    }

    map.createLayer('ground', tilesets, 0, 0)?.setDepth(0);
    map.createLayer('decor', tilesets, 0, 0)?.setDepth(2);
    map.createLayer('walls', tilesets, 0, 0)?.setDepth(5);
    map.createLayer('furniture', tilesets, 0, 0)?.setDepth(6);
    map.createLayer('canopy', tilesets, 0, 0)?.setDepth(20);

    this.collisionLayer = map.createLayer('collision', tilesets, 0, 0);
    this.collisionLayer?.setVisible(false);

    // Subtle zone boundary overlays
    this.zoneGraphics = this.add.graphics().setDepth(3);
    this.drawZoneOverlays(null);

    // Gentle glowing beacons above interactive stations
    for (const item of MAP_INTERACTABLES) {
      const cx = (item.tileX + 0.5) * TILE_SIZE;
      const cy = (item.tileY + 0.5) * TILE_SIZE - 10;
      const dot = this.add.circle(cx, cy, 2.2, 0xfef08a, 0.9).setDepth(18);
      this.tweens.add({
        targets: dot,
        y: cy - 2,
        alpha: 0.45,
        duration: 1100,
        yoyo: true,
        repeat: -1,
        ease: 'Sine.easeInOut',
      });
    }

    // Warm subtle campfire flicker in Sakura Park (tile 11, 11)
    const fireGlow = this.add
      .circle((11 + 0.5) * TILE_SIZE, (11 + 0.5) * TILE_SIZE, 16, 0xfb923c, 0.18)
      .setDepth(4);
    this.tweens.add({
      targets: fireGlow,
      scale: 1.18,
      alpha: 0.28,
      duration: 650,
      yoyo: true,
      repeat: -1,
      ease: 'Sine.easeInOut',
    });

    // Register 4-direction walk animations for all 8 avatars
    for (const avatar of AVATAR_ROSTER) {
      this.createAvatarAnims(avatar.id);
    }

    const startX = (25 + 0.5) * TILE_SIZE;
    const startY = (21 + 0.5) * TILE_SIZE;
    this.playerShadow = this.add.ellipse(startX, startY + 6, 11, 5, 0x0f172a, 0.35).setDepth(9);
    this.player = this.add
      .sprite(startX, startY, `avatar-${this.avatarId}`, DIR_COL.down)
      .setDepth(10);

    // Camera setup with integer zoom
    const worldW = MAP_WIDTH_TILES * TILE_SIZE;
    const worldH = MAP_HEIGHT_TILES * TILE_SIZE;
    this.cameras.main.setBounds(0, 0, worldW, worldH);
    this.cameras.main.setZoom(3);
    this.cameras.main.startFollow(this.player, true, 0.14, 0.14);

    if (this.input.keyboard) {
      this.cursors = this.input.keyboard.createCursorKeys();
      this.wasd = {
        up: this.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.W),
        down: this.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.S),
        left: this.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.A),
        right: this.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.D),
        ghost: this.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.G),
      };
      this.wasd.ghost.on('down', () => this.toggleGhostWalk());
    }

    this.emitHudState(true);
  }

  update(_time: number, delta: number) {
    if (!this.player || !this.cursors) return;

    let dx = 0;
    let dy = 0;
    if (this.cursors.left.isDown || this.wasd.left.isDown) dx -= 1;
    if (this.cursors.right.isDown || this.wasd.right.isDown) dx += 1;
    if (this.cursors.up.isDown || this.wasd.up.isDown) dy -= 1;
    if (this.cursors.down.isDown || this.wasd.down.isDown) dy += 1;

    if (dx !== 0 || dy !== 0) {
      const len = Math.hypot(dx, dy);
      const step = (MOVE_SPEED_PX * delta) / 1000;
      const vx = (dx / len) * step;
      const vy = (dy / len) * step;

      if (Math.abs(dx) >= Math.abs(dy)) {
        this.facing = dx < 0 ? 'left' : 'right';
      } else {
        this.facing = dy < 0 ? 'up' : 'down';
      }

      const nextX = Phaser.Math.Clamp(this.player.x + vx, 8, MAP_WIDTH_TILES * TILE_SIZE - 8);
      if (this.canWalkAt(nextX, this.player.y)) {
        this.player.x = nextX;
      }

      const nextY = Phaser.Math.Clamp(this.player.y + vy, 8, MAP_HEIGHT_TILES * TILE_SIZE - 8);
      if (this.canWalkAt(this.player.x, nextY)) {
        this.player.y = nextY;
      }

      this.playerShadow.setPosition(this.player.x, this.player.y + 6);
      this.player.anims.play(`${this.avatarId}-walk-${this.facing}`, true);
      this.emitHudState(false);
    } else {
      this.player.anims.stop();
      this.player.setTexture(`avatar-${this.avatarId}`, DIR_COL[this.facing]);
    }
  }

  public teleportToTile(tileX: number, tileY: number) {
    if (!this.player) return;
    const x = (tileX + 0.5) * TILE_SIZE;
    const y = (tileY + 0.5) * TILE_SIZE;
    this.player.setPosition(x, y);
    this.playerShadow.setPosition(x, y + 6);
    this.emitHudState(true);
  }

  public setCameraZoom(zoom: number) {
    this.cameras.main.setZoom(zoom);
  }

  public setAvatar(avatarId: string) {
    this.avatarId = avatarId;
    this.player?.anims.stop();
    this.player?.setTexture(`avatar-${avatarId}`, DIR_COL[this.facing]);
    this.emitHudState(true);
  }

  public toggleGhostWalk() {
    this.ghostWalk = !this.ghostWalk;
    this.player?.setAlpha(this.ghostWalk ? 0.65 : 1);
    this.emitHudState(true);
  }

  private canWalkAt(worldX: number, worldY: number): boolean {
    if (this.ghostWalk || !this.collisionLayer) return true;
    const offsets = [
      [-4, 2],
      [4, 2],
      [-4, 6],
      [4, 6],
    ];
    for (const [ox, oy] of offsets) {
      const tx = Math.floor((worldX + ox) / TILE_SIZE);
      const ty = Math.floor((worldY + oy) / TILE_SIZE);
      const tile = this.collisionLayer.getTileAt(tx, ty);
      if (tile && tile.index > 0) {
        return false;
      }
    }
    return true;
  }

  private drawZoneOverlays(activeId: string | null) {
    this.zoneGraphics.clear();
    for (const zone of MAP_ZONES) {
      const color = Phaser.Display.Color.HexStringToColor(zone.accentColor).color;
      const isActive = zone.id === activeId;
      const x = zone.bounds.x * TILE_SIZE;
      const y = zone.bounds.y * TILE_SIZE;
      const w = zone.bounds.width * TILE_SIZE;
      const h = zone.bounds.height * TILE_SIZE;

      this.zoneGraphics.fillStyle(color, isActive ? 0.14 : 0.04);
      this.zoneGraphics.fillRect(x, y, w, h);
      this.zoneGraphics.lineStyle(isActive ? 1.5 : 1, color, isActive ? 0.85 : 0.3);
      this.zoneGraphics.strokeRect(x + 0.5, y + 0.5, w - 1, h - 1);
    }
  }

  private emitHudState(force: boolean) {
    const tileX = Math.floor(this.player.x / TILE_SIZE);
    const tileY = Math.floor(this.player.y / TILE_SIZE);
    const biome = getBiomeAtTile(tileX, tileY);
    const zone = findZoneAtTile(tileX, tileY);
    const nearbyInteractable = findNearbyInteractable(tileX, tileY);

    if ((zone?.id ?? null) !== this.activeZoneId) {
      this.activeZoneId = zone?.id ?? null;
      this.drawZoneOverlays(this.activeZoneId);
    }

    const key = `${tileX},${tileY},${biome},${zone?.id ?? ''},${nearbyInteractable?.id ?? ''},${this.ghostWalk},${this.avatarId}`;
    if (!force && key === this.lastHudKey) return;
    this.lastHudKey = key;

    this.callbacks.onHudChange({
      biome,
      zone,
      nearbyInteractable,
      tileX,
      tileY,
      ghostWalk: this.ghostWalk,
      avatarId: this.avatarId,
    });
  }

  private createAvatarAnims(avatarId: string) {
    const texKey = `avatar-${avatarId}`;
    const dirs: Direction[] = ['down', 'up', 'left', 'right'];
    for (const dir of dirs) {
      const animKey = `${avatarId}-walk-${dir}`;
      if (this.anims.exists(animKey)) continue;
      const col = DIR_COL[dir];
      this.anims.create({
        key: animKey,
        frames: [
          { key: texKey, frame: 0 * 4 + col },
          { key: texKey, frame: 1 * 4 + col },
          { key: texKey, frame: 2 * 4 + col },
          { key: texKey, frame: 3 * 4 + col },
        ],
        frameRate: 8,
        repeat: -1,
      });
    }
  }
}
