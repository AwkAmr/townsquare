import Phaser from 'phaser';
import {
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
}

export interface WorldSceneCallbacks {
  onHudChange: (snapshot: WorldHudSnapshot) => void;
}

const AVATAR_COLS = 27;
const MOVE_SPEED_PX = 96; // 6 tiles/sec at 16px per tile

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
    this.load.image('roguelike_rpg', '/assets/tilesets/roguelike_rpg.png');
    this.load.image('roguelike_indoors', '/assets/tilesets/roguelike_indoors.png');
    this.load.spritesheet('avatars', '/assets/tilesets/rpg_urban_packed.png', {
      frameWidth: TILE_SIZE,
      frameHeight: TILE_SIZE,
    });
  }

  create() {
    const map = this.make.tilemap({ key: 'coastal-town' });
    const rpgTiles = map.addTilesetImage('roguelike_rpg', 'roguelike_rpg', TILE_SIZE, TILE_SIZE, 0, 1);
    const indTiles = map.addTilesetImage('roguelike_indoors', 'roguelike_indoors', TILE_SIZE, TILE_SIZE, 0, 1);

    if (!rpgTiles || !indTiles) {
      throw new Error('Failed to bind tilesets for coastal-town map');
    }

    const allTilesets = [rpgTiles, indTiles];
    map.createLayer('ground', allTilesets, 0, 0)?.setDepth(0);
    map.createLayer('decor', allTilesets, 0, 0)?.setDepth(2);
    map.createLayer('walls', allTilesets, 0, 0)?.setDepth(5);
    map.createLayer('furniture', allTilesets, 0, 0)?.setDepth(6);
    map.createLayer('canopy', allTilesets, 0, 0)?.setDepth(20);

    this.collisionLayer = map.createLayer('collision', allTilesets, 0, 0);
    this.collisionLayer?.setVisible(false);

    // Subtle zone boundary overlays
    this.zoneGraphics = this.add.graphics().setDepth(3);
    this.drawZoneOverlays(null);

    // Subtle interactable markers
    for (const item of MAP_INTERACTABLES) {
      const cx = (item.tileX + 0.5) * TILE_SIZE;
      const cy = (item.tileY + 0.5) * TILE_SIZE;
      this.add.circle(cx, cy - 10, 2.5, 0xfef08a, 0.9).setDepth(18);
    }

    // Create 4-direction animations for avatar 0 (columns 23..26, rows 0..2 in rpg_urban_packed.png)
    this.createAvatarAnims(0);

    const startX = (40 + 0.5) * TILE_SIZE;
    const startY = (32 + 0.5) * TILE_SIZE;
    this.playerShadow = this.add.ellipse(startX, startY + 6, 11, 5, 0x0f172a, 0.35).setDepth(9);
    this.player = this.add.sprite(startX, startY, 'avatars', this.avatarFrame(0, 'down', 0)).setDepth(10);

    // Camera setup with integer zoom
    const worldW = MAP_WIDTH_TILES * TILE_SIZE;
    const worldH = MAP_HEIGHT_TILES * TILE_SIZE;
    this.cameras.main.setBounds(0, 0, worldW, worldH);
    this.cameras.main.setZoom(3);
    this.cameras.main.startFollow(this.player, true, 0.14, 0.14);

    // Keyboard controls
    if (this.input.keyboard) {
      this.cursors = this.input.keyboard.createCursorKeys();
      this.wasd = {
        up: this.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.W),
        down: this.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.S),
        left: this.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.A),
        right: this.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.D),
        ghost: this.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.G),
      };
      this.wasd.ghost.on('down', () => {
        this.ghostWalk = !this.ghostWalk;
        this.player.setAlpha(this.ghostWalk ? 0.65 : 1);
        this.emitHudState(true);
      });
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
      this.player.anims.play(`walk-${this.facing}`, true);
      this.emitHudState(false);
    } else {
      this.player.anims.stop();
      this.player.setFrame(this.avatarFrame(0, this.facing, 0));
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

  public toggleGhostWalk() {
    this.ghostWalk = !this.ghostWalk;
    this.player?.setAlpha(this.ghostWalk ? 0.65 : 1);
    this.emitHudState(true);
  }

  private canWalkAt(worldX: number, worldY: number): boolean {
    if (this.ghostWalk || !this.collisionLayer) return true;
    // Check avatar foot box (slightly narrower than 16x16 so doorways feel effortless)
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

      this.zoneGraphics.fillStyle(color, isActive ? 0.16 : 0.05);
      this.zoneGraphics.fillRect(x, y, w, h);
      this.zoneGraphics.lineStyle(isActive ? 1.5 : 1, color, isActive ? 0.85 : 0.35);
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

    const key = `${tileX},${tileY},${biome},${zone?.id ?? ''},${nearbyInteractable?.id ?? ''},${this.ghostWalk}`;
    if (!force && key === this.lastHudKey) return;
    this.lastHudKey = key;

    this.callbacks.onHudChange({
      biome,
      zone,
      nearbyInteractable,
      tileX,
      tileY,
      ghostWalk: this.ghostWalk,
    });
  }

  private avatarFrame(avatarIndex: number, dir: Direction, stepRow: number): number {
    const colOffset: Record<Direction, number> = {
      left: 23,
      down: 24,
      up: 25,
      right: 26,
    };
    const row = avatarIndex * 3 + stepRow;
    return row * AVATAR_COLS + colOffset[dir];
  }

  private createAvatarAnims(avatarIndex: number) {
    const dirs: Direction[] = ['down', 'up', 'left', 'right'];
    for (const dir of dirs) {
      const key = `walk-${dir}`;
      if (this.anims.exists(key)) continue;
      this.anims.create({
        key,
        frames: [
          { key: 'avatars', frame: this.avatarFrame(avatarIndex, dir, 1) },
          { key: 'avatars', frame: this.avatarFrame(avatarIndex, dir, 0) },
          { key: 'avatars', frame: this.avatarFrame(avatarIndex, dir, 2) },
          { key: 'avatars', frame: this.avatarFrame(avatarIndex, dir, 0) },
        ],
        frameRate: 8,
        repeat: -1,
      });
    }
  }
}
