# TownSquare - Art Direction Brief

## World Frame

- **Fantasy**: A welcoming, sunlit coastal town and campus where teams gather for meetings, casual 1-on-1 walks on the boardwalk, campfire icebreakers, and quick tabletop minigames.
- **Core Verbs**: Walk, gather, talk (spatial proximity / private zones / podium broadcast), present, play minigames.
- **Engine & Renderer**: Phaser 3.90 (WebGL with Canvas fallback), `pixelArt: true`, nearest-neighbor filtering, integer camera zoom (`2x`, `3x`, `4x`).
- **Camera / View**: Top-down 3/4 RPG perspective, 80x60 tile world (1280x960 native px).
- **Target Platforms**: Desktop and laptop web browsers (Chrome, Firefox, Safari, Edge).

## Visual System

- **Theme Lock**: Sunlit Coastal Town & Campus. Every biome (Central Plaza, Botanical Park, Conference Hall, Corner Cafe, Arcade Pavilion, Waterfront Pier) shares the same daylight palette, architectural materials, and pixel density.
- **Grid Lock**: Strictly 16x16 px native tiles and sprites. Never mix 16x16 and 32x32 pixel art.
- **Palette Roles**:
  - Calm terrain base: sunlit meadow green (`#6ea84f`), warm beach sand (`#e7d5a8`), coastal teal water (`#4bb6c8`), light stone plaza (`#c5ccd0`), warm timber boardwalk (`#b07d4f`).
  - Architecture: cream stone, light slate/glass studio walls, warm timber cafe walls.
  - Focal accents (reserved for players, speaking indicators, private zone borders, and interactables): amber (`#d97706`), sky blue (`#2563eb`), emerald (`#16a34a`), violet (`#9333ea`).
- **UI vs. World Separation**: The 2D world stays pure crisp pixel art; the meeting HUD, chat drawer, video tiles, and minigame modals use clean modern Tailwind UI for effortless text legibility.
- **Explicit Exclusions**: No mismatched resolutions, no linear-filtered/blurred pixel art, no neon cyberpunk or dark dungeon clutter that breaks the sunlit coastal town theme.

## Technical Contract

- **Tile Size**: 16x16 px.
- **Tilesets**:
  - `roguelike_rpg.png`: 968x526 px (57x31 tiles, 1 px spacing, 0 margin, real RGBA alpha).
  - `roguelike_indoors.png`: 457x305 px (26x18 usable tiles, 1 px spacing, 0 margin, real RGBA alpha).
  - `rpg_urban_packed.png`: 432x288 px (27x18 tiles, 0 px spacing, 0 margin, real RGBA alpha; columns 23-26 provide 6 four-direction animated avatars).
- **Filtering / Mipmaps**: Nearest-neighbor (`pixelArt: true`, `roundPixels: true`, `antialias: false`), zero mipmaps.
- **License Requirement**: 100% CC0 1.0 Universal (Public Domain) or verified open-licensed assets tracked in `apps/web/public/assets/asset-manifest.json`.
