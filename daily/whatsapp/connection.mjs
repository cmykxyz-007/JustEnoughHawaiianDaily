// Shared WhatsApp connection. Nothing here reads, stores or prints chats.
import makeWASocket, {
  fetchLatestWaWebVersion,
  makeCacheableSignalKeyStore,
  useMultiFileAuthState,
} from '@whiskeysockets/baileys';
import fs from 'node:fs';

const quiet = {
  level: 'silent',
  child: () => quiet,
  trace() {}, debug() {}, info() {}, warn() {}, error() {},
};

export const digits = (jid) => String(jid || '').split('@')[0].split(':')[0].replace(/\D/g, '');

export function requirePrivateDir(dir) {
  fs.mkdirSync(dir, { recursive: true, mode: 0o700 });
  const info = fs.lstatSync(dir);
  if (!info.isDirectory() || (info.mode & 0o077) !== 0) {
    throw new Error('The WhatsApp login folder must be a private directory (mode 700).');
  }
}

export async function connect(authDir, { getMessage } = {}) {
  requirePrivateDir(authDir);
  const { state, saveCreds } = await useMultiFileAuthState(authDir);
  const { version } = await fetchLatestWaWebVersion(); // falls back to the bundled version when offline
  const sock = makeWASocket({
    version,
    logger: quiet,
    auth: { creds: state.creds, keys: makeCacheableSignalKeyStore(state.keys, quiet) },
    browser: ['Hawaiian lessons', 'Chrome', '1.0.0'],
    markOnlineOnConnect: false,
    syncFullHistory: false,
    shouldSyncHistoryMessage: () => false,
    generateHighQualityLinkPreview: false,
    getMessage: getMessage || (async () => undefined),
  });
  let saving = Promise.resolve();
  sock.ev.on('creds.update', () => {
    saving = saving.then(saveCreds, saveCreds);
  });
  return { sock, linked: Boolean(state.creds.me?.id), settled: () => saving };
}

export const closeCode = (update) => update?.lastDisconnect?.error?.output?.statusCode;
export const sleep = (ms) => new Promise((done) => setTimeout(done, ms));
