# Termix on MINI — native (no-Docker) deploy and operations

Termix is a self-hosted web terminal whose useful feature for Max is the **tmux-monitor plugin**: it
lists live tmux sessions on a registered host and attaches to them from a phone browser, which is the
thing `/sessions.html` (read-only semantic discovery) cannot do. It is the live-attach half of the
cross-host session story, not a replacement for it.

Verdict shape if asked again: it fits MINI without Docker. Whether it SHOULD stay is a separate,
legitimate question — it is a stateful service with its own auth surface sitting on the control plane,
and for a single operator plain `tmux attach` over Tailscale SSH gets the same result with less to
maintain. Offer that trade rather than defending the install.

## Measured footprint (M4 mini)

- disk after build: ~1.1 GB (a self-contained `dist` + node_modules; no Docker images)
- idle RSS: ~150 MB for the backend process
- ports: nginx on the tailnet IP, backend on `127.0.0.1:8081` (hardcoded loopback — see below)
- no Docker Desktop, no daemon, nothing to keep running beyond node + nginx

## Layout that works

```
~/termix/
  dist/              <- built on the WORKSTATION, copied over
  node_modules/      <- runtime deps only, installed on MINI
NGINX:  listen <tailnet-ip>:4090  ->  static dist/ + proxy /api + /plugin-ws to 127.0.0.1:8081
launchd: com.max.termix  (backend)
```

Build off-box. MINI also serves the gateway and media jobs; a vendor `build` there competes for RAM
(same class as the Contabo co-tenant OOM). No build toolchain is installed on MINI as a result.

## Why nginx is mandatory, not optional

1. The backend **hardcodes `127.0.0.1`** — it cannot bind the tailnet IP on its own, so it is
   unreachable from the phone without a proxy in front.
2. The vendor's documented non-Docker path (`npm run preview` / a dev:backend + dev:frontend pair)
   does **not** proxy `/api` or `/plugin-ws`. It is a development story. Serving requires a hand-written
   nginx config that routes static assets plus `/api` and the websocket path explicitly.

Do not debug the vendor's dev scripts as if they were a deploy path; write the proxy.

## The cookie trap (spent real time)

nginx sent `X-Forwarded-Proto: https` to a backend served over plain HTTP. Effect: the backend set
`Secure` cookies, so the login POST returned **200** and every subsequent request arrived
unauthenticated. This reads exactly like "authentication is broken" and is not.

Fix: forward the real scheme — `proxy_set_header X-Forwarded-Proto $scheme;` — or terminate HTTPS in
front. Diagnose by reading `Set-Cookie` on the login response and looking for `Secure=`, BEFORE reading
any auth code in the app.

## Registering MINI as the first managed host

Termix's own host registry (`POST /host/db/host`) takes `authType: "key"` and an SSH key. Generate a
DEDICATED key rather than reusing a personal one, and constrain it at the far end
(`authorized_keys` limited to `127.0.0.1` and the tailnet IP with
`no-agent-forwarding,no-X11-forwarding,pty`). Prefer this scoped local key over Tailscale SSH for the
service's own access: Tailscale SSH sessions drop when the client's tailnet identity changes, which
reads as a Termix bug.

## Per-host plugin toggles are not on the host update

The `tmux-monitor` plugin is enabled per host, and NOT by updating the host record. A host `PUT`
silently ignores it. The working call is a bulk update addressed by host id:

```
PATCH /host/bulk-update   {"updates": {"<host-id>": {"pluginEnable": ["tmux-monitor"]}}}
```

Verify in the UI that the host lists live sessions rather than trusting the call's 200.

## Proving attach survives detach

Started a real agent session inside tmux on MINI, recorded the agent PID, then attached/detached
repeatedly from a phone browser and from the workstation and confirmed the SAME PID each time. That
PID stability is the whole claim — a session that reappears with a new PID was restarted, not attached.

Sequential attach only: never two simultaneous writers. See the cross-host session rules in
`multi-host-hermes-orchestration` (attach = same process; resume = provider-native) and
`agent-session-introspection/references/cross-host-session-index.md`.

## Reaching it

- Binds tailnet-only (`100.121.158.120:4090`). Never expose publicly.
- iOS: an app that insists on HTTPS will not accept a plain tailnet IP. Mobile browser is the working
  fallback; enabling Tailscale Serve (HTTPS for the tailnet) needs the user's own Tailscale account to
  approve, so treat it as a request to the user, not an agent step.
- Admin credential lives in the macOS Keychain (`termix-admin`). Read it at runtime by keychain item
  name; never paste the value into chat, a config, or a committed file.

## Removing it cleanly

Stop and unload the launchd job, remove the nginx site and reload, then decide about `~/termix` —
its data directory is the only piece holding state. Confirm nothing else (no dispatcher, no
`sessions.html` generator) reads from it before deleting: none of the fleet tooling should depend on
Termix, only on the session index.
