// Print rendered text from a URL using an already-running Chrome debug port.
// Deliberately minimal: no packages. Node >= 22 has a global WebSocket, which the
// system python does not (websocket-client is not installed here), so node is the
// shortest CDP driver on this machine.
//
// Start the browser first, using a COPY of the user's profile so their own window
// is untouched:
//   "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new \
//     --user-data-dir=/tmp/prof --no-first-run --disable-gpu --remote-debugging-port=9331 about:blank
//
// usage: node cdp-text.mjs <url> [waitMs]
//   CDP_PORT=9331  (override if the port differs)
// Prints JSON: {url, title, text, frames} where url is the FINAL url after redirects —
// a /login or ?redirect= value there means the profile copy was not authenticated.

const url = process.argv[2];
if (!url) {
  console.error('usage: node cdp-text.mjs <url> [waitMs]');
  process.exit(2);
}
const waitMs = Number(process.argv[3] || 9000);
const port = process.env.CDP_PORT || 9331;

async function main() {
  const res = await fetch(`http://127.0.0.1:${port}/json/new?${encodeURIComponent(url)}`, { method: 'PUT' });
  if (!res.ok) throw new Error(`open target failed: ${res.status}`);
  const target = await res.json();

  const ws = new WebSocket(target.webSocketDebuggerUrl);
  let seq = 0;
  const pending = new Map();
  const send = (method, params = {}) =>
    new Promise((resolve, reject) => {
      const id = ++seq;
      pending.set(id, { resolve, reject });
      ws.send(JSON.stringify({ id, method, params }));
    });

  ws.addEventListener('message', (ev) => {
    const msg = JSON.parse(ev.data);
    const p = msg.id && pending.get(msg.id);
    if (!p) return;
    pending.delete(msg.id);
    msg.error ? p.reject(new Error(JSON.stringify(msg.error))) : p.resolve(msg.result);
  });

  await new Promise((resolve, reject) => {
    ws.addEventListener('open', resolve);
    ws.addEventListener('error', () => reject(new Error('websocket failed')));
  });

  await send('Page.enable');
  await new Promise((r) => setTimeout(r, waitMs));

  const evaluate = async (expression) => {
    const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true });
    return r?.result?.value;
  };

  const out = {
    url: await evaluate('location.href'),
    title: await evaluate('document.title'),
    text: await evaluate('document.body ? document.body.innerText : ""'),
    frames: await evaluate('document.querySelectorAll("iframe").length'),
  };

  console.log(JSON.stringify(out, null, 2));
  ws.close();
  await fetch(`http://127.0.0.1:${port}/json/close/${target.id}`);
}

main().catch((e) => {
  console.error('ERR', e.message);
  process.exit(1);
});
