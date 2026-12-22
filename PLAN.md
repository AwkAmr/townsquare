# TownSquare - Browser-Based Virtual Meeting World Plan

> A browser-based, Gather.town-inspired 2D virtual meeting space built around a cohesive **Sunlit Coastal Town & Campus** map, combining spatial proximity voice/video, screen sharing, chat and DMs, admin controls, and interactive icebreaker minigames.

---

## 1. World Concept & Multi-Biome Map Design

Instead of a single sterile office floorplan, **TownSquare** is a seamless, walkable **Sunlit Coastal Town & Campus** (~80x60 tiles at 16x16 px native, rendered at 2x-3x integer scale). Every biome naturally belongs to the same coastal town setting so the world stays visually cohesive.

```
┌─────────────────────────────────────────────────────────────────────────┐
│  [Botanical Park & Campfire]        [The Studio & Conference Hall]      │
│   • Trees, pond, stone paths         • Main Stage (Podium Broadcast)    │
│   • Campfire circle (Private Zone)   • Glass Breakout Rooms (Private)   │
│   • Icebreaker / Trivia Station      • Collaborative Whiteboard Wall    │
├─────────────────────────────────────────────────────────────────────────┤
│                     [Central Plaza & Fountain]                          │
│                      • Spawn point & Welcome Sign                       │
│                      • Quick-Warp Directory & Notice Board              │
│                      • Open social mingling (Proximity Audio)           │
├─────────────────────────────────────────────────────────────────────────┤
│  [Cozy Corner Café & Patio]         [Arcade Pavilion & Waterfront Pier] │
│   • Warm indoor seating & rugs       • Sandy beach & wooden boardwalk   │
│   • 2-4 person Private Booths        • Pier seating for 1-on-1 walks    │
│   • Connect 4 / Tic-Tac-Toe Tables   • Pictionary & Checkers/RPS Tables │
└─────────────────────────────────────────────────────────────────────────┘
```

### Spatial Zone Types
1. **Open Proximity Zones** (Plaza, paths, beach, park): Spatial voice/video fades smoothly by tile distance.
2. **Private Audio/Video Bubbles** (Café booths, Conference Breakout Rooms, Campfire Circle): Stepping inside isolates audio and video to only users in that zone (with a soft glowing floor outline and HUD badge).
3. **Broadcast / Spotlight Zone** (Conference Hall Podium): Speakers on the podium broadcast voice/video to the entire hall (or entire map when toggled by the host).
4. **Interactive Stations** (Minigame tables, Whiteboards, Notice Boards): Approaching highlights the object and shows an `[E] Interact` prompt.

---

## 2. Art Direction & Open-Licensed Assets

Theme consistency is a first-class requirement. We will not mix mismatched art styles, resolutions, or palettes.

### Primary Asset Family (100% CC0 / Public Domain)
We standardize on **Kenney's 16x16 Top-Down Pixel Art Family** (CC0 1.0 Universal - free for personal and commercial use, unified 16x16 grid, identical top-down 3/4 view, matching palette and line weight):
- **Kenney `Roguelike/RPG Pack`**: Terrain (grass, sand, water, dirt, stone), trees, flowers, bridges, docks, exterior walls and roofs.
- **Kenney `Roguelike Indoors`**: Café and studio interiors, floors, rugs, tables, chairs, couches, desks, plants, shelves, and decor.
- **Kenney `Roguelike Modern City`**: Sidewalks, plaza tiles, park benches, streetlights, and modern architectural accents.
- **Kenney `RPG Urban Pack` / `Roguelike Characters`**: 16x16 4-direction animated characters and modular hair/outfit/color variants for avatar customization.

### Visual Consistency & Asset Hygiene
1. **Single Native Grid**: Strictly **16x16 px** tiles and sprites. Rendered with `pixelArt: true`, nearest-neighbor filtering, no mipmaps, and integer zoom steps (`2x`, `3x`, `4x`).
2. **Palette Lock**: Any custom props (podium mic, game table markers, emote bubbles) are drawn to the exact same palette and 16x16 scale.
3. **UI Separation**: The meeting HUD, chat drawer, video tiles, and minigame modals use clean modern vector/Tailwind UI so text and controls remain crisp and legible over the pixel-art world.
4. **License Provenance**: Every asset pack and custom sprite is logged in `apps/web/public/assets/asset-manifest.json` with source URL, license (`CC0-1.0`), dimensions, and edit notes. All tilesets and sprites are checked for exact dimensions, clean alpha transparency, and seamless tiling before integration.

---

## 3. Feature Specification

### A. Virtual World & Presence
- **Lobby & Avatar Customizer**: Enter display name (guest auth), pick avatar sprite/colors, test mic/camera, enter room code or optional passcode.
- **Movement & Controls**: `WASD` / Arrow keys + click-to-walk (A* pathfinding), 4-direction walk animations, `G` to ghost-walk through crowded tiles, sit on chairs/benches.
- **Status & Emotes**: Status selector (Available / Busy / Away), quick emote wheel (Wave, Clap, Laugh, Thumbs Up, Heart, Confetti) floating above the avatar.
- **Navigation**: Toggleable minimap showing live player dots and biome labels, "Follow User", and "Teleport to Zone".

### B. Voice, Video & Screen Sharing (WebRTC)
- **Voice Chat + Proximity Toggle**:
  - **Proximity Mode (Default)**: Web Audio API distance attenuation + subtle stereo panning within hearing radius + optional subtle proximity ring around your avatar.
  - **Global Meeting Mode**: Toggleable by Host (or room setting) so everyone hears everyone regardless of position.
  - **Private Zone Override**: Inside a Private Zone, only zone members connect for audio/video.
- **Camera (Webcam)**: Toggle on/off, floating top video strip for nearby/zone participants, expandable Grid View / Spotlight View, live speaking-indicator border.
- **Screen Sharing**: `getDisplayMedia` (screen/window/tab + optional system audio), opens an expandable theater/PiP viewer for listeners, with host presenter controls.
- **Scalable Student-Friendly Media Layer (100+ Users Ready)**: Abstracted behind a thin `MediaTransport` interface:
  - *Proximity & Private Zones*: Dynamically connects to all peers within hearing radius or the same Private Zone and cleans up connections when walking away (no artificial 2-10 user cap).
  - *Global & Podium Broadcast (All 100+ Users)*: Generalizes to broadcast audio/video to everyone in the room or hall. In zero-cost P2P mode, supports direct P2P plus a **P2P relay-tree fan-out** so 100+ listeners can hear broadcasts with $0 media server cost.
  - *Optional SFU Mode*: Flip one env var (`MEDIA_PROVIDER=livekit`) to route large HD video/screen-share broadcasts through **LiveKit** (LiveKit Cloud free tier or self-hosted on a free-tier VM) without changing any UI, map, or proximity code.

### C. Chat & Messaging
- **General Chat**: Room-wide text chat with timestamps, links, and basic emoji reactions.
- **Nearby / Zone Chat**: Scoped automatically to people currently within your proximity or private zone.
- **Private Direct Messages (DMs)**: 1-on-1 threads with any user in the room, unread badges, and quick DM button from clicking any avatar or roster entry.

### D. Interactive Minigames (Icebreakers Around the Map)
Each minigame launches as a lightweight synced overlay while keeping voice/video active so players talk while playing:
1. **Connect 4 & Tic-Tac-Toe** (*Café Patio & Plaza Tables*): 2-player turn-based + spectators, instant rematch.
2. **Collaborative Pictionary / Whiteboard** (*Studio & Park Pavilion*): Shared real-time canvas with brush/colors/clear, word prompt + timed guessing mode or freeform diagramming mode.
3. **Campfire Icebreaker & Quick Trivia** (*Botanical Park Campfire*): Group icebreaker prompt cards ("Would You Rather", "Two Truths & a Lie") + 5-question multiple-choice trivia with live scoreboard.
4. **Boardwalk Checkers / Rock-Paper-Scissors Showdown** (*Waterfront Pier*): Fast casual match with live spectator view.

### E. Admin & Classic Meeting Controls
- **Roles**: `Host`, `Moderator`, `Member`, `Guest`.
- **Admin Controls**:
  - Mute user / Mute All
  - Disable a user's camera or stop their screen share
  - Kick / Ban user (by session)
  - Lock / Unlock room, set room passcode, toggle Waiting Room (admit/deny queue)
  - Toggle **Proximity vs. Global Voice** for the room
  - **Summon All** (teleport/gather everyone to a chosen biome, e.g., Conference Hall)
  - **Room Announcement** banner with subtle notification chime
  - Grant/revoke **Spotlight / Presenter** status
- **Classic Meeting Utilities**:
  - Raise Hand toggle + ordered hand-raise queue for Host
  - Participant Roster (live mic/cam/zone status, search, DM, Follow, Admin actions)
  - Audio/Video Device Settings modal (camera preview, live mic meter, device pickers, Push-to-Talk option)
  - Keyboard shortcuts (`M` mute, `V` video, `E` interact, `G` ghost-walk, `Enter` chat)

---

## 4. Technical Architecture

### Tech Stack
- **Monorepo**: `pnpm` workspaces
- **Frontend (`apps/web`)**: React 19 + TypeScript + Vite + Tailwind CSS v4 + **Phaser 3** (2D tilemap engine) + Zustand (UI/meeting state) + Socket.IO Client + Web Audio API / WebRTC.
- **Backend (`apps/server`)**: Node.js + TypeScript + Fastify + **Socket.IO** (spatial interest management: 20 Hz movement sync for nearby/visible players + 1 Hz batched minimap updates so 100+ concurrent players run comfortably on a single free-tier server, plus chat/DM routing, WebRTC signaling, room/admin state, and authoritative minigame engines).
- **Shared (`packages/shared`)**: TypeScript event contracts, Zod validation schemas, biome/zone definitions, and minigame state types.

### Directory Structure
```text
townsquare/
├── PLAN.md
├── package.json
├── pnpm-workspace.yaml
├── packages/
│   └── shared/                 # Event types, Zod schemas, zone & minigame contracts
├── apps/
│   ├── server/                 # Fastify + Socket.IO server
│   │   └── src/
│   │       ├── rooms/          # Room state, roles, waiting room, admin actions
│   │       ├── signaling/      # WebRTC offer/answer/ICE relay & relay-tree routing
│   │       ├── chat/           # Global, nearby, and DM routing
│   │       └── minigames/      # Server-authoritative Connect4, Pictionary, Trivia, RPS
│   └── web/                    # React + Phaser 3 browser client
│       ├── public/assets/      # Validated CC0 tilesets, sprites, Tiled map JSON, asset-manifest.json
│       └── src/
│           ├── game/           # Phaser 3 scenes, tilemap loader, player/avatar, pathfinding, zones
│           ├── media/          # MediaTransport (P2P / relay-tree / LiveKit), spatial Web Audio
│           ├── components/     # Meeting HUD, VideoStrip, ScreenShareTheater, ChatDrawer, AdminPanel
│           └── minigames/      # Interactive minigame overlays
└── docs/
    └── ART_DIRECTION.md        # Locked visual system, palette, scale, and asset checklist
```

---

## 5. Phased Implementation Roadmap

### Milestone 1 - Project Scaffold, Art Direction & Cohesive Map
- Initialize `pnpm` monorepo (`apps/web`, `apps/server`, `packages/shared`).
- Write `docs/ART_DIRECTION.md` and `asset-manifest.json`.
- Source and verify Kenney 16x16 CC0 packs (`Roguelike/RPG`, `Indoors`, `Modern City`, `RPG Urban` characters) for clean pixel dimensions, alpha, and palette consistency.
- Author the multi-biome **Sunlit Coastal Town** Tiled JSON map (6 biomes, collision layer, private zones, podium zone, interactive stations).

### Milestone 2 - Interactive 2D World & Multiplayer Presence
- Build Phaser 3 world scene with integer pixel scaling, Y-sorted avatars, smooth movement + click-to-walk, ghost-walk, chair sitting, and zone detection.
- Build Lobby & Avatar Customizer screen (Guest Display Name + optional Room Passcode).
- Wire Socket.IO real-time multiplayer state sync with server-side spatial interest management (20 Hz viewport sync + 1 Hz minimap sync, status, emotes).

### Milestone 3 - Voice, Video, Proximity Audio & Screen Share
- Implement `MediaTransport` with dynamic proximity P2P WebRTC + P2P relay-tree broadcast fan-out + optional LiveKit SFU adapter.
- Build spatial Web Audio API proximity engine (distance gain + stereo panning) with **Proximity vs. Global** toggle, Private Zone isolation, and Podium Broadcast.
- Build bottom control bar, floating Video Strip, Grid/Spotlight views, and Screen Share theater mode.

### Milestone 4 - Chat, DMs & Meeting Utilities
- Implement General Chat, Nearby/Zone Chat, and 1-on-1 Private DMs with unread counters.
- Add Participant Roster, Raise Hand queue, Device Settings modal (with mic meter), Minimap, Follow/Teleport, and keyboard shortcuts.

### Milestone 5 - Admin Controls & Room Security
- Implement Host/Moderator roles, Room Lock, Passcode, Waiting Room admit/deny.
- Implement Mute / Mute All, Force-Stop Cam/Screen, Kick/Ban, Summon All, Room Announcements, and Global/Proximity mode switch.

### Milestone 6 - Icebreaker Minigames & Polish
- Implement and place the 4 interactive minigames across the map biomes (Connect 4/Tic-Tac-Toe, Collaborative Pictionary/Whiteboard, Campfire Trivia/Icebreakers, Pier Checkers/RPS).
- Final visual and UX polish pass (ambient water animation, contact shadows, crisp HUD hierarchy, responsive layout, keyboard accessibility).
- Multi-tab browser E2E verification (movement, proximity audio falloff, private zones, broadcasts, DMs, screen share, admin controls, minigames).
