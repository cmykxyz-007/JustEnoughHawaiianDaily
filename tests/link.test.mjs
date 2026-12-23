import test from 'node:test';
import assert from 'node:assert/strict';
import { EventEmitter } from 'node:events';
import { watch } from '../daily/whatsapp/link.mjs';

const OWN = '15550001111';

function setup(user = OWN + ':7@s.whatsapp.net') {
  const ev = new EventEmitter();
  const calls = { ended: 0, loggedOut: 0, forgotten: 0, states: [] };
  const sock = {
    ev, user: { id: user },
    end: async () => { calls.ended += 1; ev.emit('connection.update', { connection: 'close' }); },
    logout: async () => { calls.loggedOut += 1; ev.emit('connection.update', { connection: 'close' }); },
  };
  const result = watch({
    sock, own: OWN, settled: async () => {}, draw: async () => '<svg/>', wait: async () => {},
    show: (state) => calls.states.push(state), forget: () => { calls.forgotten += 1; },
  });
  const closed = (statusCode) => ev.emit('connection.update', { connection: 'close', lastDisconnect: { error: { output: { statusCode } } } });
  return { ev, calls, result, closed };
}

test('the right number links, and closing afterwards is not a dropped connection', async () => {
  const { ev, calls, result } = setup();
  ev.emit('connection.update', { qr: 'code' });
  ev.emit('connection.update', { connection: 'open' });
  assert.equal(await result, 'linked');
  await new Promise(setImmediate);
  assert.deepEqual([calls.ended, calls.loggedOut, calls.forgotten], [1, 0, 0]);
});

test('a different number is unlinked and its login is deleted', async () => {
  const { ev, calls, result } = setup('15559998888:3@s.whatsapp.net');
  ev.emit('connection.update', { connection: 'open' });
  assert.equal(await result, 'again');
  await new Promise(setImmediate);
  assert.ok(calls.states.includes('wrong'));
  assert.deepEqual([calls.loggedOut, calls.forgotten], [1, 1]);
});

test('the reconnect WhatsApp asks for after a scan keeps the new login', async () => {
  const { calls, result, closed } = setup();
  closed(515);
  assert.equal(await result, 'again');
  assert.equal(calls.forgotten, 0);
});

test('a refused login is cleared before the next code', async () => {
  const { calls, result, closed } = setup();
  closed(401);
  assert.equal(await result, 'again');
  assert.equal(calls.forgotten, 1);
});
