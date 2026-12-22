# TownSquare

Browser-based 2D virtual meeting world inspired by Gather.town, built around a cohesive multi-biome coastal town map rather than a single static office.

## Planned Features

- **Multi-Biome Virtual Map**: Walkable coastal town and campus with a central plaza, waterfront boardwalk, botanical park and campfire clearing, cozy corner cafe, studio and conference hall, and an arcade pavilion.
- **Spatial Voice & Video**: Proximity-based spatial audio with a toggle for room-wide global voice, sound-isolated private zones, podium broadcast, webcam strip/grid views, and screen sharing.
- **100+ User Friendly Media Architecture**: Dynamic proximity P2P WebRTC and relay-tree broadcast fan-out with a pluggable `MediaTransport` interface (optional LiveKit SFU support).
- **Chat & Direct Messages**: General room chat, nearby/zone chat, and 1-on-1 private direct messages.
- **Icebreaker Minigames**: Interactive stations placed around the map (Connect 4 / Tic-Tac-Toe, collaborative Pictionary / whiteboard, campfire trivia and icebreakers, boardwalk Checkers / RPS) that run alongside voice and video.
- **Admin & Meeting Controls**: Host/moderator roles, mute/mute-all, kick/ban, room lock, passcodes, waiting room, raise hand queue, summon-all, announcements, minimap, and emotes.

## Tech Stack

- **Frontend**: React, TypeScript, Vite, Tailwind CSS, Phaser 3, Zustand, Socket.IO Client, WebRTC / Web Audio API
- **Backend**: Node.js, TypeScript, Fastify, Socket.IO
- **Shared**: TypeScript schemas and contracts (`packages/shared`)
- **Assets**: Cohesive 16x16 CC0 pixel art (Kenney top-down packs)

## Project Plan

See [PLAN.md](./PLAN.md) for the full architecture, biome layout, asset guidelines, and milestone roadmap.

## Status

In active planning and early setup (Milestone 1 upcoming).
