import { z } from 'zod';

export const TILE_SIZE = 16;
export const MAP_WIDTH_TILES = 52;
export const MAP_HEIGHT_TILES = 38;

export const BiomeIdSchema = z.enum([
  'plaza',
  'park',
  'studio',
  'cafe',
  'arcade',
  'waterfront',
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
  radiusTiles: z.number().positive().default(2.2),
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

export const AVATAR_ROSTER = [
  { id: 'boy', label: 'Alex' },
  { id: 'woman', label: 'Maya' },
  { id: 'villager1', label: 'Sam' },
  { id: 'villager2', label: 'Nora' },
  { id: 'villager3', label: 'Leo' },
  { id: 'villager4', label: 'Hana' },
  { id: 'inspector', label: 'Devon' },
  { id: 'noble', label: 'Clara' },
] as const;

export const BIOME_BOOKMARKS: BiomeBookmark[] = [
  {
    id: 'plaza',
    name: 'Town Plaza',
    spawnX: 25,
    spawnY: 21,
    color: '#d97706',
    tagline: 'Sunlit square, fountain, and notice board',
  },
  {
    id: 'park',
    name: 'Sakura Park',
    spawnX: 11,
    spawnY: 13,
    color: '#16a34a',
    tagline: 'Cherry blossoms, pond, and campfire grove',
  },
  {
    id: 'studio',
    name: 'Conference Hall',
    spawnX: 41,
    spawnY: 12,
    color: '#2563eb',
    tagline: 'Speaker podium, sketch wall, and breakout rooms',
  },
  {
    id: 'cafe',
    name: 'Corner Cafe',
    spawnX: 11,
    spawnY: 29,
    color: '#b45309',
    tagline: 'Warm timber booths, tea bar, and patio',
  },
  {
    id: 'arcade',
    name: 'Arcade Courtyard',
    spawnX: 26,
    spawnY: 31,
    color: '#9333ea',
    tagline: 'Outdoor game tables and lounge benches',
  },
  {
    id: 'waterfront',
    name: 'Waterfront Pier',
    spawnX: 43,
    spawnY: 31,
    color: '#0284c7',
    tagline: 'Golden sand beach and ocean boardwalk deck',
  },
];

export const MAP_ZONES: MapZone[] = [
  {
    id: 'zone-campfire',
    name: 'Campfire Grove',
    biome: 'park',
    kind: 'private',
    bounds: { x: 7, y: 8, width: 7, height: 6 },
    accentColor: '#f97316',
    description: 'Private audio circle around the park campfire',
  },
  {
    id: 'zone-library',
    name: 'Garden Library Lounge',
    biome: 'plaza',
    kind: 'private',
    bounds: { x: 21, y: 3, width: 10, height: 7 },
    accentColor: '#10b981',
    description: 'Quiet coworking and reading pavilion north of the plaza',
  },
  {
    id: 'zone-podium',
    name: 'Conference Stage Podium',
    biome: 'studio',
    kind: 'broadcast',
    bounds: { x: 38, y: 4, width: 8, height: 4 },
    accentColor: '#3b82f6',
    description: 'Broadcasts voice and video to everyone in the hall',
  },
  {
    id: 'zone-breakout-a',
    name: 'Breakout Room A',
    biome: 'studio',
    kind: 'private',
    bounds: { x: 34, y: 12, width: 6, height: 5 },
    accentColor: '#6366f1',
    description: 'Sound-isolated meeting nook',
  },
  {
    id: 'zone-breakout-b',
    name: 'Breakout Room B',
    biome: 'studio',
    kind: 'private',
    bounds: { x: 44, y: 12, width: 6, height: 5 },
    accentColor: '#6366f1',
    description: 'Sound-isolated meeting nook',
  },
  {
    id: 'zone-cafe-booth-1',
    name: 'Cafe Booth 1',
    biome: 'cafe',
    kind: 'private',
    bounds: { x: 4, y: 24, width: 6, height: 5 },
    accentColor: '#d97706',
    description: 'Cozy corner table for small syncs',
  },
  {
    id: 'zone-cafe-booth-2',
    name: 'Cafe Booth 2',
    biome: 'cafe',
    kind: 'private',
    bounds: { x: 11, y: 24, width: 6, height: 5 },
    accentColor: '#d97706',
    description: 'Window booth for 2-4 people',
  },
  {
    id: 'zone-pier-lounge',
    name: 'Pier End Deck',
    biome: 'waterfront',
    kind: 'private',
    bounds: { x: 40, y: 29, width: 8, height: 7 },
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
    tileX: 25,
    tileY: 15,
    radiusTiles: 2.2,
  },
  {
    id: 'station-campfire-trivia',
    label: 'Campfire Trivia & Icebreakers',
    kind: 'minigame_trivia',
    biome: 'park',
    tileX: 10,
    tileY: 11,
    radiusTiles: 2.4,
  },
  {
    id: 'station-stage-podium',
    label: 'Speaker Podium',
    kind: 'podium',
    biome: 'studio',
    tileX: 41,
    tileY: 6,
    radiusTiles: 2.0,
  },
  {
    id: 'station-studio-whiteboard',
    label: 'Studio Whiteboard & Pictionary',
    kind: 'minigame_pictionary',
    biome: 'studio',
    tileX: 41,
    tileY: 9,
    radiusTiles: 2.2,
  },
  {
    id: 'station-cafe-connect4',
    label: 'Patio Connect 4 Table',
    kind: 'minigame_connect4',
    biome: 'cafe',
    tileX: 19,
    tileY: 30,
    radiusTiles: 2.2,
  },
  {
    id: 'station-arcade-tictactoe',
    label: 'Arcade Tic-Tac-Toe Table',
    kind: 'minigame_tictactoe',
    biome: 'arcade',
    tileX: 23,
    tileY: 30,
    radiusTiles: 2.2,
  },
  {
    id: 'station-arcade-pictionary',
    label: 'Courtyard Sketch Board',
    kind: 'minigame_pictionary',
    biome: 'arcade',
    tileX: 27,
    tileY: 30,
    radiusTiles: 2.2,
  },
  {
    id: 'station-pier-rps',
    label: 'Boardwalk RPS Showdown',
    kind: 'minigame_rps',
    biome: 'waterfront',
    tileX: 43,
    tileY: 32,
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
  if (tileY < 19) {
    if (tileX < 20) return 'park';
    if (tileX >= 32) return 'studio';
    return 'plaza';
  }
  if (tileY < 25 && tileX >= 18 && tileX < 34) {
    return 'plaza';
  }
  if (tileX < 21) return 'cafe';
  if (tileX < 35) return 'arcade';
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
