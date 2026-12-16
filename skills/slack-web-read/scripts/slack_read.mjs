// Read Slack channels from the web client's own session. See SKILL.md for the launch recipe.
// env: CDP_PORT (default 9333), TEAM (workspace id, e.g. E09EQ48AGDV), CHANNELS (comma-separated names)
const port = process.env.CDP_PORT || 9333;
const TEAM = process.env.TEAM;
const CHANNELS = (process.env.CHANNELS || '').split(',').filter(Boolean);
const HISTORY_LIMIT = process.env.HISTORY_LIMIT || '200';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

if (!TEAM || !CHANNELS.length) {
  console.error('need TEAM and CHANNELS');
  process.exit(2);
}

async function connect(wsUrl) {
  const ws = new WebSocket(wsUrl);
  await new Promise((res, rej) => {
    ws.addEventListener('open', res);
    ws.addEventListener('error', rej);
  });
  let id = 0;
  const pending = new Map();
  ws.addEventListener('message', (ev) => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) {
      const p = pending.get(m.id);
      pending.delete(m.id);
      m.error ? p.reject(new Error(JSON.stringify(m.error))) : p.resolve(m.result);
    }
  });
  const send = (method, params = {}) =>
    new Promise((resolve, reject) => {
      const mid = ++id;
      pending.set(mid, { resolve, reject });
      ws.send(JSON.stringify({ id: mid, method, params }));
    });
  return { send, ws };
}

const ev = async (conn, expression) => {
  const r = await conn.send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true });
  if (r?.exceptionDetails) return 'JS_ERR ' + JSON.stringify(r.exceptionDetails).slice(0, 300);
  return r?.result?.value;
};

const PAGE_SCRIPT = (channels, limit) => `
(async () => {
  const wanted = ${JSON.stringify(channels)};
  const cfg = JSON.parse(localStorage.getItem('localConfig_v2') || '{}');
  let token = null, team = null;
  for (const [tid, t] of Object.entries(cfg.teams || {})) {
    if (t && t.token) { token = t.token; team = tid; break; }
  }
  if (!token) { const bd = window.boot_data || {}; token = bd.api_token; team = bd.team_id; }
  const post = async (method, params) => {
    const body = new URLSearchParams(Object.assign({ token }, params));
    const r = await fetch('/api/' + method, {
      method: 'POST', credentials: 'include',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body,
    });
    return r.json();
  };
  const out = { token: token ? 'present' : 'MISSING', team, channels: {} };
  const users = {};
  const ul = await post('users.list', { limit: '600' });
  if (ul && ul.members) for (const u of ul.members) {
    users[u.id] = (u.profile && (u.profile.display_name || u.profile.real_name)) || u.name || u.id;
  }
  const counts = await post('client.counts', {});
  const byName = {};
  for (const c of (counts && counts.channels) || []) {
    const info = await post('conversations.info', { channel: c.id });
    const nm = info && info.channel && info.channel.name;
    if (nm) byName[nm] = c.id;
  }
  for (const name of wanted) {
    const cid = byName[name];
    if (!cid) { out.channels[name] = { ok: false, error: 'channel_not_found' }; continue; }
    const hist = await post('conversations.history', { channel: cid, limit: ${JSON.stringify(limit)} });
    const pins = await post('pins.list', { channel: cid });
    const msgs = ((hist && hist.messages) || []).slice().reverse().map(m => ({
      ts: m.ts,
      when: new Date(parseFloat(m.ts) * 1000).toISOString().slice(0, 16).replace('T', ' '),
      user: users[m.user] || m.user || m.bot_id || '?',
      text: (m.text || '').replace(/<([^|>]+)\\|([^>]+)>/g, '$2').replace(/<([^>]+)>/g, '$1'),
      replies: m.reply_count || 0,
      reactions: Object.entries(m.reactions || {}).map(([k, v]) => k + ':' + v.count).join(' '),
    }));
    out.channels[name] = {
      ok: !!(hist && hist.ok), error: hist && hist.error, channel: cid, count: msgs.length,
      pins: ((pins && pins.items) || []).map(i => ({ by: users[(i.message || {}).user] || '', txt: ((i.message || {}).text || '').slice(0, 800) })),
      messages: msgs,
    };
  }
  return JSON.stringify(out);
})()
`;

async function main() {
  const list = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
  let page = list.find((t) => t.type === 'page' && t.url.includes('app.slack.com'));
  if (!page) {
    const r = await fetch(`http://127.0.0.1:${port}/json/new?${encodeURIComponent('https://app.slack.com/client/' + TEAM)}`, { method: 'PUT' });
    page = await r.json();
    await sleep(14000);
  }
  const conn = await connect(page.webSocketDebuggerUrl);
  await conn.send('Page.enable');
  await conn.send('Page.navigate', { url: `https://app.slack.com/client/${TEAM}` });
  await sleep(14000);
  const res = await ev(conn, PAGE_SCRIPT(CHANNELS, HISTORY_LIMIT));
  if (typeof res !== 'string') {
    console.error('BAD ' + JSON.stringify(res).slice(0, 400));
    process.exit(1);
  }
  console.log(res);
  conn.ws.close();
}

main().catch((e) => {
  console.error('ERR ' + e.message);
  process.exit(1);
});
