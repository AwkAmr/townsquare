import { z } from 'zod';

export const RoleSchema = z.enum(['host', 'moderator', 'member', 'guest']);
export type Role = z.infer<typeof RoleSchema>;

export const PresenceStatusSchema = z.enum(['available', 'busy', 'away']);
export type PresenceStatus = z.infer<typeof PresenceStatusSchema>;

export const DirectionSchema = z.enum(['down', 'up', 'left', 'right']);
export type Direction = z.infer<typeof DirectionSchema>;

export const PlayerStateSchema = z.object({
  id: z.string().min(1),
  displayName: z.string().min(1).max(32),
  role: RoleSchema,
  avatarId: z.string().min(1),
  x: z.number(),
  y: z.number(),
  direction: DirectionSchema,
  status: PresenceStatusSchema,
  zoneId: z.string().nullable(),
  isMuted: z.boolean(),
  isCameraOn: z.boolean(),
  isScreenSharing: z.boolean(),
  isHandRaised: z.boolean(),
});
export type PlayerState = z.infer<typeof PlayerStateSchema>;

export const VoiceModeSchema = z.enum(['proximity', 'global']);
export type VoiceMode = z.infer<typeof VoiceModeSchema>;

export interface RoomSummary {
  id: string;
  name: string;
  voiceMode: VoiceMode;
  isLocked: boolean;
  playerCount: number;
}
