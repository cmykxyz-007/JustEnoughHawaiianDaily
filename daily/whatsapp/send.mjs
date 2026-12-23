// Send one lesson video to one chat, wait for WhatsApp's receipts, then disconnect.
// Reads a JSON job on stdin and prints exactly one JSON line. It never lists or reads chats.
//
//   {"action":"send", "auth_dir", "own_number", "send_to", "video", "sha256", "seconds", "thumb", "caption", "keep"}
//   {"action":"check", "auth_dir", "own_number", "send_to", "id", "keep"}
//
// Results: delivered | accepted | rejected | unconfirmed (it may have gone out, so never resend)
//          failed | unlinked (nothing was sent, so trying again is safe)
//          waiting (check only: still not delivered)
import crypto from 'node:crypto';
import fs from 'node:fs';
import { pathToFileURL } from 'node:url';

export function validate(job) {
  const problems = [];
  if (!['send', 'check'].includes(job.action)) problems.push('action');
  if (!/^\d{8,15}@s\.whatsapp\.net$/.test(job.send_to || '')) problems.push('send_to must be one direct chat');
  if (!/^\d{8,15}$/.test(job.own_number || '')) problems.push('own_number');
  if (!job.auth_dir) problems.push('auth_dir');
  if (job.action === 'check' && !/^[A-Z0-9]{10,64}$/i.test(job.id || '')) problems.push('id');
  if (job.action === 'send') {
    if (typeof job.caption !== 'string' || !job.caption.trim() || job.caption.length > 1000) problems.push('caption');
    if (!/^[0-9a-f]{64}$/.test(job.sha256 || '')) problems.push('sha256');
    if (!/\/lesson-\d{3}\.mp4$/.test(job.video || '')) problems.push('video must be a numbered lesson');
  }
  return problems;
}

export function loadVideo(job) {
  const info = fs.lstatSync(job.video);
  if (!info.isFile() || info.size > 5_000_000) throw new Error('The lesson video is missing or too large.');
  const video = fs.readFileSync(job.video);
  if (crypto.createHash('sha256').update(video).digest('hex') !== job.sha256) throw new Error('The lesson video changed since it was checked.');
  return video;
}

async function run(job) {
  const problems = validate(job);
  if (problems.length) return { state: 'failed', why: 'Bad job: ' + problems.join(', ') };
  const video = job.action === 'send' ? loadVideo(job) : null;
  const { BufferJSON, generateMessageIDV2 } = await import('@whiskeysockets/baileys');
  const { closeCode, connect, digits, sleep } = await import('./connection.mjs');
  const kept = () => {
    try { return JSON.parse(fs.readFileSync(job.keep, 'utf8'), BufferJSON.reviver); } catch { return {}; }
  };

  // If the other phone was off, WhatsApp may ask for the message again later. Only our own lesson can be repeated.
  const { sock, linked, settled } = await connect(job.auth_dir, {
    getMessage: async (key) => { const last = kept(); return last.id === key.id ? last.message : undefined; },
  });
  if (!linked) { await sock.end(undefined).catch(() => {}); return { state: 'unlinked', why: 'No linked WhatsApp login.' }; }

  let id = job.id || null;
  let handedOver = false;
  let accepted = false;
  let status = 0;
  let refusal = null;
  let closed = null;
  sock.ws.on('CB:ack,class:message', (node) => {
    if (node.attrs.id !== id) return;
    if (node.attrs.error) refusal = String(node.attrs.error); else accepted = true;
  });
  sock.ev.on('messages.update', (updates) => {
    for (const { key, update } of updates) {
      if (key.id !== id || !key.fromMe) continue;
      if (typeof update.status === 'number') {
        if (update.status === 0) refusal ??= String(update.messageStubParameters?.[0] ?? 'error');
        else status = Math.max(status, update.status);
      }
    }
  });
  const opened = new Promise((resolve) => {
    sock.ev.on('connection.update', (update) => {
      if (update.connection === 'open') resolve(true);
      if (update.connection === 'close') { closed = closeCode(update) ?? 'closed'; resolve(false); }
    });
  });
  const finish = async (result) => { await settled(); await sock.end(undefined).catch(() => {}); await settled(); return result; };

  const open = await Promise.race([opened, sleep(45_000).then(() => false)]);
  if (!open) {
    const state = closed === 401 ? 'unlinked' : 'failed';
    return finish({ state, why: closed === 401 ? 'WhatsApp unlinked this device.' : `Could not connect (${closed ?? 'timeout'}).` });
  }
  if (digits(sock.user?.id) !== job.own_number) return finish({ state: 'failed', why: 'A different WhatsApp number is linked.' });

  if (job.action === 'send') {
    const [contact] = await sock.onWhatsApp(job.send_to);
    if (!contact?.exists || digits(contact.jid) !== digits(job.send_to)) return finish({ state: 'failed', why: 'That number was not found on WhatsApp.' });
    id = generateMessageIDV2(sock.user.id);
    const content = { video, mimetype: 'video/mp4', caption: job.caption, seconds: Math.round(job.seconds), width: 1080, height: 1440 };
    if (job.thumb) content.jpegThumbnail = fs.readFileSync(job.thumb).toString('base64');
    try {
      const sending = sock.sendMessage(job.send_to, content, { messageId: id });
      handedOver = true; // from here on, assume it may have gone out
      const sent = await sending;
      fs.writeFileSync(job.keep, JSON.stringify({ id, message: sent.message }, BufferJSON.replacer), { mode: 0o600 });
    } catch (error) {
      return finish({ state: handedOver ? 'unconfirmed' : 'failed', id, why: String(error?.message || error).slice(0, 160) });
    }
  }

  const waitUntil = Date.now() + (job.action === 'send' ? 90_000 : 30_000);
  while (Date.now() < waitUntil && !refusal && status < 3 && closed === null) await sleep(250);
  if (status >= 3) { await sleep(1500); return finish({ state: 'delivered', id }); }
  if (refusal) return finish({ state: 'rejected', id, why: `WhatsApp refused it (code ${refusal}).` });
  if (job.action === 'check') return finish({ state: 'waiting', id });
  return finish(accepted || status >= 2 ? { state: 'accepted', id } : { state: 'unconfirmed', id, why: 'WhatsApp did not confirm it.' });
}

if (process.argv[1] && import.meta.url === pathToFileURL(fs.realpathSync(process.argv[1])).href) {
  // The library can write to stdout. Keep that stream for our single result line.
  const print = process.stdout.write.bind(process.stdout);
  for (const name of ['log', 'info', 'warn', 'error', 'debug']) console[name] = () => {};
  let result;
  try { result = await run(JSON.parse(fs.readFileSync(0, 'utf8'))); }
  catch (error) { result = { state: 'failed', why: String(error?.message || error).slice(0, 160) }; }
  print(JSON.stringify(result) + '\n', () => process.exit(0));
}
