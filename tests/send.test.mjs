import test from 'node:test';
import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { loadVideo, validate } from '../daily/whatsapp/send.mjs';

const good = {
  action: 'send', auth_dir: '/x', own_number: '15550001111', send_to: '15550002222@s.whatsapp.net',
  video: '/x/lesson-001.mp4', sha256: 'a'.repeat(64), seconds: 14, caption: 'Aloha',
};

test('a complete job is accepted', () => assert.deepEqual(validate(good), []));

test('only one direct chat can ever be a target', () => {
  for (const to of ['', '120363000000000000@g.us', 'status@broadcast', '15550002222@s.whatsapp.net,15550003333@s.whatsapp.net', '123@newsletter', '15550002222']) {
    assert.ok(validate({ ...good, send_to: to }).length, to);
  }
});

test('only a numbered lesson with a caption and checksum can be sent', () => {
  assert.ok(validate({ ...good, video: '/etc/passwd' }).length);
  assert.ok(validate({ ...good, caption: ' ' }).length);
  assert.ok(validate({ ...good, caption: 'x'.repeat(1001) }).length);
  assert.ok(validate({ ...good, sha256: 'nope' }).length);
  assert.ok(validate({ ...good, action: 'delete' }).length);
});

test('a changed video is refused', () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'lesson-'));
  const video = path.join(dir, 'lesson-001.mp4');
  fs.writeFileSync(video, 'video');
  const sha256 = crypto.createHash('sha256').update('video').digest('hex');
  assert.equal(loadVideo({ video, sha256 }).toString(), 'video');
  fs.writeFileSync(video, 'other');
  assert.throws(() => loadVideo({ video, sha256 }), /changed/);
  fs.rmSync(dir, { recursive: true });
});

test('a bad job prints one clear line and sends nothing', () => {
  const run = spawnSync(process.execPath, [new URL('../daily/whatsapp/send.mjs', import.meta.url).pathname], { input: '{"action":"send"}', encoding: 'utf8' });
  const lines = run.stdout.trim().split('\n');
  assert.equal(lines.length, 1);
  assert.equal(JSON.parse(lines[0]).state, 'failed');
});
