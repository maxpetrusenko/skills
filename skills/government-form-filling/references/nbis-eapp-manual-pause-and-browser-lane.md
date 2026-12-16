# NBIS/eApp manual pause + browser lane lessons

Session signal: Max was filling an NBIS/eApp form from a prefilled Desktop SF86 PDF plus Notion/local ledgers. During the live authenticated session, he said to stop updating the page and save it first.

Durable lesson:

- Treat any automated interaction with eApp as a page update, including keepalive scripts, mouse movements, snapshots that may focus controls, direct URL jumps, and validation-fix JavaScript.
- Do not start keepalive/heartbeat automation for eApp unless Max explicitly accepts that tradeoff. It can protect against timeout, but it can also disturb manual review/save and create distrust.
- When Max says “stop updating”, “save first”, or otherwise takes over the form manually, immediately stop page automation and wait. Do not keep inspecting the form “just to check”; the pause request is a hard boundary.
- If a keepalive is already running, stop only the keepalive process if that can be done without touching the web page. Then stop. Do not follow it with a fresh browser snapshot or further audit.
- Respect the requested browser lane. In this session Max wanted `gstack/browse`, not `browser-use`; switching lanes mid-session created friction. Use the active gstack tab and in-app navigation unless a clear blocker forces an announced fallback.

Suggested response after a manual pause:

"Stopped. I won't touch the page again until you tell me to resume. If any keepalive was running, it is off."

Do not include sensitive field values in the pause response.