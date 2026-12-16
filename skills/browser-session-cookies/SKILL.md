---
name: browser-session-cookies
description: Use when a real logged-in session is needed for research.
---

# Browser Session Cookies (macOS) — real logged-in sessions for headless research

Access sites that require the user's real login (FB Marketplace, private groups,
etc.) inside a headless browse session (gstack browse). Covers locating the
session, decrypting cookies from a Chromium profile, importing, and verifying.

## When to use
- User says "use my logged-in X session" (FB, LinkedIn, etc.) for research.
- `$B cookie-import-browser <browser> --domain <site>` returns `Imported 0 cookies`.
- The session isn't in the assumed browser/profile (check Brave! Chrome profiles
  often only hold tracking cookies — `datr/fr/sb` for FB — not login cookies).

## Workflow

1. **Locate the login.** Scan browser cookie DBs for the target domain's session
   cookies. FB login = `c_user` + `xs` (+ `sb`, `fr`, `datr`, `presence`).
   Tracking-only cookies (`datr/fr/sb`) mean NOT logged in.
   ```bash
   python3 - <<'EOF'
   import sqlite3, glob
   for base in ["/Users/<user>/Library/Application Support/BraveSoftware/Brave-Browser",
                "/Users/<user>/Library/Application Support/Google/Chrome"]:
       for db in glob.glob(base + "/*/Cookies"):
           try:
               con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
               rows = con.execute("SELECT host_key,name FROM cookies WHERE host_key LIKE '%facebook%'").fetchall()
               print(db.split('/')[-2], rows)
               con.close()
           except Exception as e: print(e)
   EOF
   ```
   Check every profile (Default, Profile 2, Profile 3, ...) and Brave first —
   Brave Default is a common hiding spot.

2. **Get the keychain password** (per browser service name):
   ```bash
   security find-generic-password -w -s "Brave Safe Storage"   # Brave
   # Chrome Safe Storage | Microsoft Edge Safe Storage | Arc Safe Storage
   ```

3. **Decrypt.** Use `scripts/decrypt_chromium_cookies.py` (verified working).
   Key gotchas baked into it:
   - PBKDF2 input is the **base64 string itself**, NOT its decoded bytes:
     `hashlib.pbkdf2_hmac('sha1', pw.encode(), b'saltysalt', 1003, 16)`.
     Using the decoded bytes silently yields garbage that "decrypts" fine.
   - Cookie payload = `v10` prefix (3B) + AES-128-CBC (key above, IV = 16 spaces
     0x20) + PKCS7 padding, then **strip a 32-byte metadata prefix** from the
     plaintext — the real value starts at byte 32.
   - Uses `openssl enc -d -aes-128-cbc -nopad` (no pycryptodome needed).

4. **Import into gstack browse**: navigate to the site FIRST, then import JSON:
   ```bash
   $B goto https://www.facebook.com/
   $B cookie-import /tmp/cookies.json   # JSON array; domain may keep leading dot
   $B reload
   ```

5. **Verify login** (never assume): check for account-specific markers.
   ```bash
   $B js "document.body.innerText.includes('Marketplace') || document.body.innerText.slice(0,150)"
   ```

## Using the session without a browser

If the work is plain HTTP (APIs, server-rendered frames, page-after-page scraping),
skip gstack browse entirely — build a header from the decrypted JSON and call the
site directly. This is the difference between a crawl of hundreds of URLs being
practical or not: no browser startup, no render waits, trivially parallel with a
thread pool.

```python
import json
c = json.load(open('/tmp/cookies.json'))
header = "; ".join(f"{x['name']}={x['value']}" for x in c if x.get('value'))
# urllib/requests: headers={'Cookie': header}
```

For `curl -b`, write a Netscape jar instead — `domain<TAB>TRUE|FALSE<TAB>/<TAB>FALSE<TAB>0<TAB>name<TAB>value`,
keeping the leading dot on the domain when the cookie has one. Cookie values are
often percent-encoded (`Mozilla%2F5.0...`); leave them exactly as decrypted.

Verify the session really authenticated before trusting a long crawl — find a
member-only marker in the response (`window.ssIsMember = true` style) rather than
assuming a 200 means logged in. A 400 "invalid character in header value" on the
first fetch means pad bytes survived decryption; see the pitfalls below.

## Pitfalls
- `cookie-import-browser --domain facebook.com` returns `Imported 0 cookies`
  even when cookies exist: its SQL uses exact `host_key IN (...)` and FB cookies
  have host_key `.facebook.com` (leading dot). Manual decrypt+import sidesteps it.
- The importer's browser list may not include the browser holding the session.
- FB masks phone numbers **server-side** in Marketplace descriptions
  (`+628****2900`); the masked digits never appear in the HTML (only hashes).
  Full numbers appear only when the seller typed them plainly. Contact via
  Messenger, or check for unmasked numbers in other listings.
- Keychain `security` may trigger an Allow dialog; gstack uses
  `find-generic-password -s <service> -w` (no `-a`).
- A decrypted value can end in 0x10 bytes when the plaintext filled a whole block:
  PKCS7 padding of exactly 16. An `if val[-1] < 16` unpad check misses that case, and
  the padded cookie then poisons the request header — the server answers 400
  "found an invalid character in header value" and every authenticated fetch fails.
  Unpad with `<= 16` (the script is fixed), or strip trailing bytes equal to `val[-1]`
  when it is <= 16. Symptom to remember: a 400 on the FIRST authenticated fetch, with
  cookie values that look correct when printed.

## Support files
- `scripts/decrypt_chromium_cookies.py` — decrypt any Chromium profile's cookies
  for a domain into gstack-compatible JSON.
- `scripts/analyze_photos_gemini.py` — bulk photo analysis via direct Gemini API
  (for comparing listing/rental photos when harness vision returns no text).
- `references/facebook-marketplace-workflow.md` — logged-in FB Marketplace
  research: location switching, listing extraction JS, phone masking, photo
  download, worked example: Ubud/Bali rental hunting near Moksa.
- `references/telegram-cli-mining.md` — mining chats via tdl (list, export
  topics, raw sender IDs, download media).
