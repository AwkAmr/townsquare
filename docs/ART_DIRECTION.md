# TownSquare - Art Direction Brief

## World Frame

- **Fantasy**: A lush, intimate, sunlit coastal village and campus where teams gather for meetings, casual walks on the ocean pier, sakura-park campfire icebreakers, and quick courtyard minigames.
- **Core Verbs**: Walk, gather, talk (spatial proximity / private zones / podium broadcast), present, play minigames.
- **Engine & Renderer**: Phaser 3.90 (WebGL with Canvas fallback), `pixelArt: true`, nearest-neighbor filtering, integer camera zoom (`2x`, `3x`, `4x`).
- **Camera / View**: Top-down 3/4 RPG perspective, compact 52x38 tile world (832x608 native px) so every screen is dense, lively, and never empty.
- **Target Platforms**: Desktop and laptop web browsers.

## Visual System

- **Theme Lock**: Sunlit Coastal Village & Campus using a single cohesive hand-shaded 16x16 pixel art family (**Ninja Adventure Asset Pack** by Pixel-Boy & AAA, 100% CC0 Public Domain).
- **Grid Lock**: Strictly 16x16 px native tiles and sprites with 0 px spacing.
- **Visual Craft**:
  - Richly shaded 3x3 sakura cherry-blossom, emerald, and golden-autumn trees with overlapping canopies players walk beneath.
  - Proper 9-slice autotiled transitions between sunlit grass, warm dirt trails, golden beach sand, and turquoise foam-edged coastal water.
  - Warm cream/terracotta interior walls, ornate tiled floors, bookshelves, lanterns, market awnings, banners, stone archways, flowerbeds, stepping stones, and a moored wooden rowboat.
  - 8 expressive 16x16 4-direction animated character avatars from the exact same palette and outline weight.
- **UI vs. World Separation**: The 2D world stays pure crisp pixel art; the meeting HUD, chat drawer, video tiles, and minigame modals use clean modern Tailwind UI.
- **License Requirement**: 100% CC0 1.0 Universal (Public Domain), tracked in `apps/web/public/assets/asset-manifest.json`.
