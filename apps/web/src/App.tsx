import { useEffect, useRef, useState } from 'react';
import { AVATAR_ROSTER, BIOME_BOOKMARKS } from '@townsquare/shared';
import { Compass, Ghost, MapPin, Radio, Shield, Sparkles, User } from 'lucide-react';
import { createWorldGame, type WorldController } from './game/createGame.js';
import type { WorldHudSnapshot } from './game/WorldScene.js';

const ZOOM_LEVELS = [2, 3, 4] as const;

export default function App() {
  const mountRef = useRef<HTMLDivElement | null>(null);
  const controllerRef = useRef<WorldController | null>(null);
  const [zoom, setZoom] = useState<number>(3);
  const [hud, setHud] = useState<WorldHudSnapshot>({
    biome: 'plaza',
    zone: null,
    nearbyInteractable: null,
    tileX: 25,
    tileY: 21,
    ghostWalk: false,
    avatarId: AVATAR_ROSTER[0].id,
  });

  useEffect(() => {
    if (!mountRef.current) return;
    const controller = createWorldGame(mountRef.current, {
      onHudChange: (snapshot) => setHud(snapshot),
    });
    controllerRef.current = controller;

    return () => {
      controller.game.destroy(true);
      controllerRef.current = null;
    };
  }, []);

  const currentBiome = BIOME_BOOKMARKS.find((b) => b.id === hud.biome) ?? BIOME_BOOKMARKS[0];
  const currentAvatarIndex = AVATAR_ROSTER.findIndex((a) => a.id === hud.avatarId);
  const currentAvatar = AVATAR_ROSTER[currentAvatarIndex] ?? AVATAR_ROSTER[0];

  const handleZoom = (nextZoom: number) => {
    setZoom(nextZoom);
    controllerRef.current?.scene.setCameraZoom(nextZoom);
  };

  const handleTeleport = (x: number, y: number) => {
    controllerRef.current?.scene.teleportToTile(x, y);
  };

  const handleGhostToggle = () => {
    controllerRef.current?.scene.toggleGhostWalk();
  };

  const handleCycleAvatar = () => {
    const next = AVATAR_ROSTER[(currentAvatarIndex + 1) % AVATAR_ROSTER.length];
    controllerRef.current?.scene.setAvatar(next.id);
  };

  return (
    <div className="relative h-screen w-screen overflow-hidden bg-slate-950 select-none">
      <div ref={mountRef} className="h-full w-full" />

      {/* Top-left location & acoustic zone indicator */}
      <div className="pointer-events-none fixed top-4 left-4 flex flex-col gap-2">
        <div className="pointer-events-auto flex items-center gap-2.5 rounded-xl border border-white/10 bg-slate-900/85 px-3.5 py-2 shadow-lg backdrop-blur-md">
          <MapPin className="h-4 w-4 text-amber-400" />
          <span className="text-sm font-semibold text-white">{currentBiome.name}</span>
          <span className="text-xs text-slate-400">
            ({hud.tileX}, {hud.tileY})
          </span>
        </div>

        {hud.zone ? (
          <div className="flex items-center gap-2 rounded-xl border border-white/10 bg-slate-900/85 px-3 py-1.5 text-xs font-medium text-slate-100 shadow-md backdrop-blur-md">
            {hud.zone.kind === 'broadcast' ? (
              <Radio className="h-3.5 w-3.5 text-sky-400" />
            ) : (
              <Shield className="h-3.5 w-3.5 text-emerald-400" />
            )}
            <span>{hud.zone.name}</span>
            <span className="rounded bg-white/10 px-1.5 py-0.5 text-[10px] uppercase tracking-wide text-slate-300">
              {hud.zone.kind === 'broadcast' ? 'Podium Broadcast' : 'Private Audio'}
            </span>
          </div>
        ) : (
          <div className="flex items-center gap-2 rounded-xl border border-white/10 bg-slate-900/70 px-3 py-1.5 text-xs text-slate-300 backdrop-blur-md">
            <Compass className="h-3.5 w-3.5 text-slate-400" />
            <span>Open Proximity Area</span>
          </div>
        )}
      </div>

      {/* Top-right view & avatar controls */}
      <div className="fixed top-4 right-4 flex items-center gap-2">
        <button
          type="button"
          onClick={handleCycleAvatar}
          title="Switch character avatar"
          className="flex items-center gap-1.5 rounded-xl border border-white/10 bg-slate-900/85 px-3 py-2 text-xs font-medium text-slate-200 shadow-md backdrop-blur-md transition hover:bg-slate-800/90"
        >
          <User className="h-3.5 w-3.5 text-amber-400" />
          <span>{currentAvatar.label}</span>
        </button>

        <button
          type="button"
          onClick={handleGhostToggle}
          title="Walk through obstacles (G)"
          className={`flex items-center gap-1.5 rounded-xl border px-3 py-2 text-xs font-medium shadow-md backdrop-blur-md transition ${
            hud.ghostWalk
              ? 'border-amber-400/50 bg-amber-500/20 text-amber-200'
              : 'border-white/10 bg-slate-900/85 text-slate-200 hover:bg-slate-800/90'
          }`}
        >
          <Ghost className="h-3.5 w-3.5" />
          <span>Ghost (G)</span>
        </button>

        <div className="flex items-center rounded-xl border border-white/10 bg-slate-900/85 p-1 shadow-md backdrop-blur-md">
          {ZOOM_LEVELS.map((z) => (
            <button
              key={z}
              type="button"
              onClick={() => handleZoom(z)}
              className={`rounded-lg px-2.5 py-1 text-xs font-medium transition ${
                zoom === z
                  ? 'bg-amber-500 text-slate-950'
                  : 'text-slate-300 hover:bg-white/10 hover:text-white'
              }`}
            >
              {z}x
            </button>
          ))}
        </div>
      </div>

      {/* Bottom-center interactable prompt + biome quick-warp bar */}
      <div className="pointer-events-none fixed inset-x-0 bottom-4 flex flex-col items-center gap-2.5 px-4">
        {hud.nearbyInteractable && (
          <div className="flex items-center gap-2 rounded-full border border-amber-400/40 bg-slate-900/90 px-4 py-1.5 text-xs font-medium text-amber-100 shadow-lg backdrop-blur-md">
            <Sparkles className="h-3.5 w-3.5 text-amber-400" />
            <kbd className="rounded bg-amber-400/20 px-1.5 py-0.5 font-mono text-[11px] text-amber-300">
              E
            </kbd>
            <span>{hud.nearbyInteractable.label}</span>
          </div>
        )}

        <div className="pointer-events-auto flex flex-wrap items-center justify-center gap-1.5 rounded-2xl border border-white/10 bg-slate-900/85 p-1.5 shadow-xl backdrop-blur-md">
          {BIOME_BOOKMARKS.map((biome) => {
            const active = biome.id === hud.biome;
            return (
              <button
                key={biome.id}
                type="button"
                onClick={() => handleTeleport(biome.spawnX, biome.spawnY)}
                className={`rounded-xl px-3 py-1.5 text-xs font-medium transition ${
                  active
                    ? 'bg-white text-slate-950 shadow-sm'
                    : 'text-slate-300 hover:bg-white/10 hover:text-white'
                }`}
              >
                {biome.name}
              </button>
            );
          })}
        </div>
      </div>
    </div>
  );
}
