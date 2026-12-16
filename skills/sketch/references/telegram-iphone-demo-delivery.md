# Telegram/iPhone demo delivery notes

Use when a visual/browser demo is being shared to Max over Telegram.

## Preference and constraint

Max cannot open `localhost` links from Telegram on iPhone. Do not leave the final result as only `http://localhost:...` or `file://...`.

## Preferred delivery order

1. **Native media artifact first**: PNG/JPG/MP4/GIF sent via `MEDIA:/absolute/path` when the point is to show the result, not let Max interact with it.
2. **Self-contained HTML + screenshot**: keep the HTML locally for inspection, but send a phone-readable screenshot/poster/video to Telegram.
3. **Temporary public URL** when interaction matters: use an ngrok/cloudflared/localtunnel URL to expose the existing local server, then schedule cleanup.

## Field-tested commands

Check/serve the local demo:
```bash
python3 -m http.server 18888 --bind 127.0.0.1 --directory /tmp/hermes-creative-skills-demo
```

Expose temporarily if `ngrok` is available:
```bash
ngrok http 18888 --log stdout
curl -s http://127.0.0.1:4040/api/tunnels | python3 -m json.tool
```

Schedule cleanup through Hermes cron/tooling or a shell timer:
```bash
pkill -f 'ngrok http 18888' || true
pkill -f 'python3 -m http.server 18888 --bind 127.0.0.1 --directory /tmp/hermes-creative-skills-demo' || true
```

## Screenshot fallback

If Pillow is unavailable and ImageMagick cannot render SVG/text due missing delegates (`gs`/Freetype), render HTML/SVG with headless Chrome:
```bash
'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' \
  --headless=new --disable-gpu --no-first-run --no-default-browser-check \
  --hide-scrollbars --window-size=1080,1920 \
  --screenshot=/tmp/demo.png file:///tmp/demo.svg
```

Verify the generated media with `file`, size checks, and `vision_analyze` before sending.
