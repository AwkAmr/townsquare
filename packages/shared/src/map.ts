import { z } from 'zod';

export const TILE_SIZE = 16;
export const MAP_WIDTH_TILES = 80;
export const MAP_HEIGHT_TILES = 60;

export const BiomeIdSchema = z.enum([
  'plaza',
  'park',
  'studio',
  'cafe',
  'waterfront',
  'arcade',
]);
export type BiomeId = z.infer<typeof BiomeIdSchema>;

export const ZoneKindSchema = z.enum(['open', 'private', 'broadcast']);
export type ZoneKind = z.infer<typeof ZoneKindSchema>;

export const RectTilesSchema = z.object({
  x: z.number().int().nonnegative(),
  y: z.number().int().nonnegative(),
  width: z.number().int().positive(),
  height: z.number().int().positive(),
});
export type RectTiles = z.infer<typeof RectTilesSchema>;

export const MapZoneSchema = z.object({
  id: z.string().min(1),
  name: z.string().min(1),
  biome: BiomeIdSchema,
  kind: ZoneKindSchema,
  bounds: RectTilesSchema,
  accentColor: z.string().regex(/^#[0-9a-fA-F]{6}$/),
  description: z.string(),
});
export type MapZone = z.infer<typeof MapZoneSchema>;

export const InteractableKindSchema = z.enum([
  'minigame_connect4',
  'minigame_tictactoe',
  'minigame_pictionary',
  'minigame_trivia',
  'minigame_rps',
  'whiteboard',
  'notice_board',
  'podium',
]);
export type InteractableKind = z.infer<typeof InteractableKindSchema>;

export const MapInteractableSchema = z.object({
  id: z.string().min(1),
  label: z.string().min(1),
  kind: InteractableKindSchema,
  biome: BiomeIdSchema,
  tileX: z.number().int().nonnegative(),
  tileY: z.number().int().nonnegative(),
  radiusTiles: z.number().positive().default(2),
});
export type MapInteractable = z.infer<typeof MapInteractableSchema>;

export const BiomeBookmarkSchema = z.object({
  id: BiomeIdSchema,
  name: z.string().min(1),
  spawnX: z.number().int().nonnegative(),
  spawnY: z.number().int().nonnegative(),
  color: z.string().regex(/^#[0-9a-fA-F]{6}$/),
  tagline: z.string(),
});
export type BiomeBookmark = z.infer<typeof BiomeBookmarkSchema>;

export const BIOME_BOOKMARKS: BiomeBookmark[] = [
  {
    id: 'plaza',
    name: 'Central Plaza',
    spawnX: 40,
    spawnY: 30,
    color: '#d97706',
    tagline: 'Town square, fountain, and quick-warp directory',
  },
  {
    id: 'park',
    name: 'Botanical Park',
    spawnX: 16,
    spawnY: 14,
    color: '#16a34a',
    tagline: 'Shaded trails, pond, and campfire circle',
  },
  {
    id: 'studio',
    name: 'Conference Hall',
    spawnX: 60,
    spawnY: 15,
    color: '#2563eb',
    tagline: 'Main stage podium, whiteboard, and breakout rooms',
  },
  {
    id: 'cafe',
    name: 'Corner Cafe',
    spawnX: 16,
    spawnY: 44,
    color: '#b45309',
    tagline: 'Cozy indoor booths and sunlit patio tables',
  },
  {
    id: 'arcade',
    name: 'Arcade Pavilion',
    spawnX: 48,
    spawnY: 44,
    color: '#9333ea',
    tagline: 'Icebreaker game tables and casual lounge',
  },
  {
    id: 'waterfront',
    name: 'Waterfront Pier',
    spawnX: 67,
    spawnY: 48,
    color: '#0284c7',
    tagline: 'Sandy beach, wooden boardwalk, and ocean dock',
  },
];

export const MAP_ZONES: MapZone[] = [
  {
    id: 'zone-campfire',
    name: 'Campfire Circle',
    biome: 'park',
    kind: 'private',
    bounds: { x: 11, y: 11, width: 10, height: 8 },
    accentColor: '#f97316',
    description: 'Private audio circle around the park campfire',
  },
  {
    id: 'zone-podium',
    name: 'Conference Stage Podium',
    biome: 'studio',
    kind: 'broadcast',
    bounds: { x: 56, y: 6, width: 8, height: 4 },
    accentColor: '#3b82f6',
    description: 'Broadcasts voice and video to everyone in the hall',
  },
  {
    id: 'zone-breakout-a',
    name: 'Breakout Room A',
    biome: 'studio',
    kind: 'private',
    bounds: { x: 47, y: 16, width: 9, height: 7 },
    accentColor: '#6366f1',
    description: 'Sound-isolated glass meeting room',
  },
  {
    id: 'zone-breakout-b',
    name: 'Breakout Room B',
    biome: 'studio',
    kind: 'private',
    bounds: { x: 64, y: 16, width: 9, height: 7 },
    accentColor: '#6366f1',
    description: 'Sound-isolated glass meeting room',
  },
  {
    id: 'zone-cafe-booth-1',
    name: 'Cafe Booth 1',
    biome: 'cafe',
    kind: 'private',
    bounds: { x: 8, y: 39, width: 7, height: 6 },
    accentColor: '#d97706',
    description: 'Cozy corner table for small syncs',
  },
  {
    id: 'zone-cafe-booth-2',
    name: 'Cafe Booth 2',
    biome: 'cafe',
    kind: 'private',
    bounds: { x: 18, y: 39, width: 7, height: 6 },
    accentColor: '#d97706',
    description: 'Window booth for 2-4 people',
  },
  {
    id: 'zone-pier-lounge',
    name: 'Pier End Deck',
    biome: 'waterfront',
    kind: 'private',
    bounds: { x: 64, y: 50, width: 10, height: 6 },
    accentColor: '#0ea5e9',
    description: 'Quiet oceanfront hangout deck',
  },
];

export const MAP_INTERACTABLES: MapInteractable[] = [
  {
    id: 'station-notice-board',
    label: 'Town Notice Board',
    kind: 'notice_board',
    biome: 'plaza',
    tileX: 40,
    tileY: 25,
    radiusTiles: 2.2,
  },
  {
    id: 'station-campfire-trivia',
    label: 'Campfire Trivia & Icebreakers',
    kind: 'minigame_trivia',
    biome: 'park',
    tileX: 16,
    tileY: 15,
    radiusTiles: 2.5,
  },
  {
    id: 'station-stage-podium',
    label: 'Speaker Podium',
    kind: 'podium',
    biome: 'studio',
    tileX: 60,
    tileY: 8,
    radiusTiles: 2,
  },
  {
    id: 'station-studio-whiteboard',
    label: 'Studio Whiteboard & Pictionary',
    kind: 'minigame_pictionary',
    biome: 'studio',
    tileX: 60,
    tileY: 12,
    radiusTiles: 2.2,
  },
  {
    id: 'station-cafe-connect4',
    label: 'Patio Connect 4 Table',
    kind: 'minigame_connect4',
    biome: 'cafe',
    tileX: 28,
    tileY: 45,
    radiusTiles: 2.2,
  },
  {
    id: 'station-arcade-tictactoe',
    label: 'Arcade Tic-Tac-Toe Table',
    kind: 'minigame_tictactoe',
    biome: 'arcade',
    tileX: 46,
    tileY: 44,
    radiusTiles: 2.2,
  },
  {
    id: 'station-arcade-pictionary',
    label: 'Courtyard Sketch Board',
    kind: 'minigame_pictionary',
    biome: 'arcade',
    tileX: 52,
    tileY: 44,
    radiusTiles: 2.2,
  },
  {
    id: 'station-pier-rps',
    label: 'Boardwalk RPS Showdown',
    kind: 'minigame_rps',
    biome: 'waterfront',
    tileX: 69,
    tileY: 52,
    radiusTiles: 2.2,
  },
];

export function isTileInRect(tileX: number, tileY: number, rect: RectTiles): boolean {
  return (
    tileX >= rect.x &&
    tileX < rect.x + rect.width &&
    tileY >= rect.y &&
    tileY < rect.y + rect.height
  );
}

export function findZoneAtTile(tileX: number, tileY: number, zones: MapZone[] = MAP_ZONES): MapZone | null {
  for (const zone of zones) {
    if (isTileInRect(tileX, tileY, zone.bounds)) {
      return zone;
    }
  }
  return null;
}

export function getBiomeAtTile(tileX: number, tileY: number): BiomeId {
  if (tileY < 24) {
    return tileX < 40 ? 'park' : 'studio';
  }
  if (tileY < 37 && tileX >= 28 && tileX < 54) {
    return 'plaza';
  }
  if (tileX < 34) {
    return 'cafe';
  }
  if (tileX < 58) {
    return 'arcade';
  }
  return 'waterfront';
}

export function getTileDistance(ax: number, ay: number, bx: number, by: number): number {
  return Math.hypot(ax - bx, ay - by);
}

export function findNearbyInteractable(
  tileX: number,
  tileY: number,
  interactables: MapInteractable[] = MAP_INTERACTABLES,
): MapInteractable | null {
  let closest: MapInteractable | null = null;
  let bestDist = Infinity;

  for (const item of interactables) {
    const dist = getTileDistance(tileX, tileY, item.tileX, item.tileY);
    if (dist <= item.radiusTiles && dist < bestDist) {
      closest = item;
      bestDist = dist;
    }
  }
  return closest;
}
