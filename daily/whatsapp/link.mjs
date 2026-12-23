// Link one WhatsApp number by QR code.
//   node link.mjs /path/to/config.json
// Serves a page on this computer only. It keeps the link only if the number that scanned
// matches "own_number" in the config, and it never copies your chat history.
import http from 'node:http';
import fs from 'node:fs';
import { pathToFileURL } from 'node:url';
import { closeCode, connect, digits, sleep } from './connection.mjs';

const PAGE = `<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Link WhatsApp</title><style>
body{font:20px/1.45 -apple-system,sans-serif;margin:0;min-height:100vh;display:grid;place-items:center;background:#fffdf6;color:#153b37}
main{text-align:center;padding:24px;max-width:560px}h1{font:600 30px/1.2 Georgia,serif;margin:0 0 6px}
#qr{width:380px;height:380px;margin:18px auto;background:#fff;border-radius:16px;display:grid;place-items:center;box-shadow:0 1px 8px #0002}
#qr svg{width:350px;height:350px}p{margin:8px 0}.big{font-size:26px;font-weight:650;color:#075c4d}
</style><main><h1>Link your WhatsApp</h1><p>Use your personal WhatsApp, not WhatsApp Business.</p>
<p><b>Settings &rarr; Linked Devices &rarr; Link a Device</b>, then point the camera here.</p>
<div id="qr"></div><p id="state" aria-live="polite"></p></main><script>
const words={starting:'Getting a code…',scan:'The code refreshes by itself.',finishing:'Scanned. Finishing up…',linked:'Linked. You can close this page.',
wrong:'That was a different number, so it was unlinked. Scan with your personal WhatsApp.',refused:'WhatsApp did not accept that. Getting a new code…',expired:'This page timed out.'};
let last='';async function tick(){try{const v=await(await fetch('/state',{cache:'no-store'})).json();const s=document.getElementById('state');
s.textContent=words[v.state]||v.state;s.className=v.state==='linked'?'big':'';if(v.svg!==last){document.getElementById('qr').innerHTML=v.svg;last=v.svg}}
catch{document.getElementById('state').textContent='This page is no longer running.'}setTimeout(tick,1000)}tick();</script></html>`;

// Watch one connection. Resolves to 'linked', or to 'again' when a new connection is needed.
export function watch({ sock, settled, own, show, forget, draw, wait = sleep }) {
  return new Promise((resolve) => {
    let over = false;
    const finish = (result) => { if (!over) { over = true; resolve(result); } };
    sock.ev.on('connection.update', async (update) => {
      if (over) return; // closing our own finished connection must not look like a dropped one
      if (update.qr) show('scan', await draw(update.qr));
      if (update.isNewLogin) show('finishing');
      if (update.connection === 'open') {
        if (digits(sock.user?.id) !== own) {
          show('wrong');
          await sock.logout().catch(() => {});
          forget();
          await wait(6000);
          return finish('again');
        }
        show('finishing');
        await wait(20_000); // let the new device finish registering its keys
        await settled();
        finish('linked');
        await sock.end(undefined).catch(() => {});
      } else if (update.connection === 'close') {
        await settled();
        if (closeCode(update) === 401) { show('refused'); forget(); await wait(3000); }
        finish('again'); // 515 after a scan means "reconnect to finish"; 408 means the codes ran out
      }
    });
  });
}

async function main(configPath) {
  const { default: QRCode } = await import('qrcode');
  const config = JSON.parse(fs.readFileSync(configPath, 'utf8'));
  const own = digits(config.own_number);
  if (own.length < 8) throw new Error('Set own_number in the config first.');
  const port = Number(process.env.LINK_PORT || 8799);
  const deadline = Date.now() + Number(process.env.LINK_MINUTES || 30) * 60_000;

  let view = { state: 'starting', svg: '' };
  const show = (state, svg = '') => {
    if (view.state !== state) console.log(new Date().toISOString(), state);
    view = { state, svg };
  };
  const forget = () => fs.rmSync(config.auth_dir, { recursive: true, force: true });
  const draw = (code) => QRCode.toString(code, { type: 'svg', margin: 1 });

  const server = http.createServer((request, response) => {
    const host = request.headers.host;
    if (host !== `127.0.0.1:${port}` && host !== `localhost:${port}`) { response.writeHead(403).end(); return; }
    const headers = { 'cache-control': 'no-store', 'x-frame-options': 'DENY' };
    if (request.url === '/state') response.writeHead(200, { ...headers, 'content-type': 'application/json' }).end(JSON.stringify(view));
    else if (request.url === '/') response.writeHead(200, { ...headers, 'content-type': 'text/html' }).end(PAGE);
    else response.writeHead(404).end();
  });

  server.listen(port, '127.0.0.1', async () => {
    let result = 'again';
    while (result !== 'linked' && Date.now() < deadline) {
      try {
        const { sock, settled } = await connect(config.auth_dir);
        result = await watch({ sock, settled, own, show, forget, draw });
      } catch (error) {
        console.log('retrying:', error.message);
      }
      if (result === 'again') await sleep(1500);
    }
    show(result === 'linked' ? 'linked' : 'expired');
    await sleep(15_000);
    process.exit(result === 'linked' ? 0 : 1);
  });
}

if (process.argv[1] && import.meta.url === pathToFileURL(fs.realpathSync(process.argv[1])).href) await main(process.argv[2]);
