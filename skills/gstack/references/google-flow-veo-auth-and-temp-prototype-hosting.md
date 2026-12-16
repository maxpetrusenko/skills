# Google Flow/Veo auth + temporary prototype hosting notes

Session-derived operational notes for browser/prototype workflows involving Google Flow/Veo and phone-openable URLs.

## Google Flow/Veo URL reality

- Marketing page: `https://labs.google/flow/about`
- App URL: `https://labs.google/fx/tools/flow`
- The older/guessed URL `https://labs.google.com/fx/tools/flow` returned 404 in this session.

## Auth pitfall

Google Flow uses Google OAuth for AI Test Kitchen / Labs. Automation browsers may fail even when cookies are partially imported:

- Browserbase-style browser showed Google sign-in and then `Couldn’t sign you in: This browser or app may not be secure`.
- gstack/browser could see `max.petrusenko.agent@gmail.com` in the account chooser, but the account was marked `Signed out`.
- Importing `labs.google`, `.labs.google`, `accounts.google.com`, `.google.com`, and `google.com` cookies from Chrome Profile 3 did not bypass auth.
- Clicking the account in gstack led to a Google reCAPTCHA/challenge path, not a usable Flow session.

Practical guidance: do not burn cycles fighting Google login automation. If Flow generation is the task and the browser hits Google account challenge / reCAPTCHA / insecure-browser errors, stop that lane, deliver the prompts/artifact, and ask for manual generation from real Chrome/Profile 3 or for generated clip URLs/files.

## Flow prompt handoff pattern

For Veo/Flow background-video prototypes:

1. Keep web copy/CTA out of the video prompt.
2. Prompt each clip as 5-8 seconds, vertical 9:16, no text/captions/logos/packaging.
3. Preserve continuity with phrases like `continuing from the previous shot with the same pastry`.
4. Include a combined multi-scene prompt, but also provide separate per-scene prompts because Flow may work better one clip at a time.
5. Build the webpage with `<video>` slots and a top-level config array so generated URLs can be dropped in later.

## Temporary phone-openable URL pattern

If `cloudflared` or `ngrok` are unavailable, two fallbacks worked/partly worked:

### localtunnel

Command:

```bash
npx --yes localtunnel --port 8080 --local-host 127.0.0.1 --print-requests
```

Caveat: localtunnel may show a `Tunnel website ahead!` interstitial to browsers, requiring the host IP. This is annoying for phone review, so prefer a cleaner tunnel if possible.

### localhost.run

Command:

```bash
ssh -o StrictHostKeyChecking=no -o ServerAliveInterval=30 -R 80:127.0.0.1:8080 nokey@localhost.run
```

This produced a clean HTTPS URL like `https://<id>.lhr.life` and loaded the prototype directly in browser verification.

## Verification checklist

Before sending the URL:

```bash
python3 -m http.server 8080 --bind 127.0.0.1
curl -I -L --max-time 20 "$PUBLIC_URL"
curl -s -L --max-time 20 "$PUBLIC_URL" -o /tmp/check.html
python3 - <<'PY'
from pathlib import Path
s = Path('/tmp/check.html').read_text(errors='ignore')
print('title_ok', 'Yeast-Free Croissant Story' in s)
print('video_slots', s.count('<video'))
PY
```

Then open with gstack/browser and verify the title/content, not a tunnel warning.