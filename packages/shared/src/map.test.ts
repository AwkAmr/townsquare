import { describe, expect, it } from 'vitest';
import {
  BIOME_BOOKMARKS,
  MAP_HEIGHT_TILES,
  MAP_INTERACTABLES,
  MAP_WIDTH_TILES,
  MAP_ZONES,
  findNearbyInteractable,
  findZoneAtTile,
  getBiomeAtTile,
} from './map.js';

describe('shared map metadata and helpers', () => {
  it('keeps all biome bookmarks within map bounds', () => {
    for (const bookmark of BIOME_BOOKMARKS) {
      expect(bookmark.spawnX).toBeGreaterThanOrEqual(0);
      expect(bookmark.spawnX).toBeLessThan(MAP_WIDTH_TILES);
      expect(bookmark.spawnY).toBeGreaterThanOrEqual(0);
      expect(bookmark.spawnY).toBeLessThan(MAP_HEIGHT_TILES);
    }
  });

  it('keeps all zones within map bounds', () => {
    for (const zone of MAP_ZONES) {
      expect(zone.bounds.x + zone.bounds.width).toBeLessThanOrEqual(MAP_WIDTH_TILES);
      expect(zone.bounds.y + zone.bounds.height).toBeLessThanOrEqual(MAP_HEIGHT_TILES);
    }
  });

  it('detects private and broadcast zones accurately', () => {
    expect(findZoneAtTile(11, 10)?.id).toBe('zone-campfire');
    expect(findZoneAtTile(41, 6)?.kind).toBe('broadcast');
    expect(findZoneAtTile(25, 21)).toBeNull();
  });

  it('resolves biomes across the coastal town', () => {
    expect(getBiomeAtTile(25, 21)).toBe('plaza');
    expect(getBiomeAtTile(11, 13)).toBe('park');
    expect(getBiomeAtTile(41, 10)).toBe('studio');
    expect(getBiomeAtTile(11, 29)).toBe('cafe');
    expect(getBiomeAtTile(26, 31)).toBe('arcade');
    expect(getBiomeAtTile(43, 31)).toBe('waterfront');
  });

  it('finds closest interactable within radius', () => {
    const podium = findNearbyInteractable(41, 7);
    expect(podium?.id).toBe('station-stage-podium');
    expect(findNearbyInteractable(0, 0)).toBeNull();
    expect(MAP_INTERACTABLES.length).toBeGreaterThanOrEqual(6);
  });
});
