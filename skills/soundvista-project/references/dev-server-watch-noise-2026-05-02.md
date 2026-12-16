# Dev server watch-pattern noise — 2026-05-02

Context: During a SoundVista design-parity continuation, the CRA dev server was running as a background process with a watch pattern matching `Compiled successfully`. The process output history contained both transient `Failed to compile` blocks from partial edits and later successful compilations. Because the watch pattern matched repeatedly, Hermes kept receiving noisy background notifications that mixed stale failure lines with fresh success lines.

Root cause observed:
- The failures were historical hot-reload states, not the current app state.
- Example transient errors:
  - `src/components/Navbar/Navbar.js`: undefined `useLobbyMobilePlayer` during a partial navbar edit.
  - `src/pages/LobbyPage.js`: undefined `figmaLobbyCards` during a partial lobby refactor.
- Fresh checks showed the current state was healthy:
  - `npm run build` compiled successfully.
  - `curl http://localhost:3200/lobby` returned `200`.

Reusable response pattern:
1. Do not trust a background watch notification as current truth when it includes mixed success/failure history.
2. Poll the process and inspect recent logs enough to identify whether errors are stale or active.
3. Verify independently with `npm run build` and a route probe such as `curl -sS -o /dev/null -w '%{http_code}\n' http://localhost:3200/lobby`.
4. If the server is healthy but notifications keep firing from a broad watch pattern, kill the noisy background process and restart the dev server cleanly without that watch pattern.
5. Report the new session id and route probe result.

Commands used:

```bash
cd /Users/maxpetrusenko/Desktop/Projects/SoundVista/soundvista
npm run build
curl -sS -o /dev/null -w '%{http_code}\n' http://localhost:3200/lobby
REACT_APP_DEV_AUTH_BYPASS=1 PORT=3200 npm start
```

Pitfall: Do not restart reflexively before checking whether there is an active error; a stale watcher transcript can look broken while the live server is fine. But if the only remaining issue is repeated notification spam, restarting the process without the broad watch pattern is the clean fix.