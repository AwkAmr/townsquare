import Fastify from 'fastify';
import cors from '@fastify/cors';
import { Server as SocketIOServer } from 'socket.io';
import { BIOME_BOOKMARKS, MAP_ZONES } from '@townsquare/shared';

const PORT = Number(process.env.PORT ?? 3001);
const HOST = process.env.HOST ?? '0.0.0.0';
const CLIENT_ORIGIN = process.env.CLIENT_ORIGIN ?? 'http://localhost:5173';

async function start() {
  const app = Fastify({ logger: true });

  await app.register(cors, {
    origin: CLIENT_ORIGIN,
    credentials: true,
  });

  app.get('/health', async () => ({
    status: 'ok',
    service: 'townsquare-server',
    biomes: BIOME_BOOKMARKS.length,
    zones: MAP_ZONES.length,
  }));

  const io = new SocketIOServer(app.server, {
    cors: {
      origin: CLIENT_ORIGIN,
      credentials: true,
    },
  });

  io.on('connection', (socket) => {
    app.log.info({ socketId: socket.id }, 'Client connected');
    socket.on('disconnect', () => {
      app.log.info({ socketId: socket.id }, 'Client disconnected');
    });
  });

  await app.listen({ port: PORT, host: HOST });
}

start().catch((err) => {
  console.error(err);
  process.exit(1);
});
