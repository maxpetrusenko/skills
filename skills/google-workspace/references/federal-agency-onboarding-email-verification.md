# Federal Agency Onboarding Email Verification

Use this when Max forwards or asks about an email that looks like a new-hire onboarding message from a U.S. federal agency — Treasury, IRS, SSA, HHS, DHS, DoD, GSA, etc. — and wants to know if it's real before replying, especially when the sender domain is truncated, the message asks to "Reply All" with a mailing address, or it mentions equipment shipping, PIV card pickup, or remote system access.

This is **phishing-triage-adjacent** but distinct: the goal is to *prove legitimacy* (or fail-closed) before Max acts on a real federal onboarding workflow. PIV cards, Azure Virtual Desktop (AVD) onboarding, and "Reply All with your address" patterns are common in legitimate federal hiring, which is exactly what makes them effective phishing templates.

## Verification workflow

### 1. Pull the message via `gws`

If `gws` is authenticated, prefer it over `google_api.py` for full MIME access:

```bash
# Find the message by subject (most reliable when sender is truncated)
gws gmail users messages list \
  --params '{"userId":"me","q":"subject:(Welcome to Treasury)","maxResults":5}' \
  --format json

# Fetch the full message — body parts, all headers, attachments
gws gmail users messages get \
  --params '{"userId":"me","id":"MESSAGE_ID","format":"full"}' \
  --format json
```

Save the full output to a file before parsing — `gws` prints a `Using keyring backend: keyring` banner on stdout that breaks naive `json.load` if you pipe it directly:

```bash
gws gmail users messages get \
  --params '{"userId":"me","id":"MESSAGE_ID","format":"full"}' \
  > /Users/maxpetrusenko/Desktop/<review-folder>/msg.json 2>&1
```

`--output PATH` is also supported; either way, strip the `Using keyring backend: keyring\n` line before `json.loads`:

```python
import json, re
raw = open('/path/msg.json').read()
m = json.loads(re.sub(r'^Using keyring backend:.*?\n', '', raw, count=1))
```

### 2. Verify sender domain from auth headers (NOT from the visible "From:" line)

The visible `From:` header can be a display name with a friendly label; the **authentication-results** header is the ground truth. Look for these strings in `Authentication-Results` and `ARC-Authentication-Results`:

```
dmarc=pass (p=REJECT sp=REJECT dis=NONE) header.from=<agency>.gov
dkim=pass header.d=<agency>.gov
spf=pass (...) smtp.mailfrom=<agency>.gov
```

A pass with **`p=REJECT`** is the strongest possible signal — Treasury, SSA, IRS, and other major federal agencies publish DMARC policies that *reject* (bounce) any email that fails DKIM/SPF alignment. Anything forged gets dropped at the recipient's mail server, so if the message landed in Max's inbox with `dmarc=pass p=REJECT`, it is real.

Also look for the receiving chain to be consistent with the agency:

```
Received: from <host>.<agency>.gov (...) by mx.google.com ...
Received: from <host>.<agency>.gov with ESMTPS ...
```

Examples of legitimate Treasury send paths (from real 2026 onboarding):
- `ce-extmail3.treasury.gov` (edge MTA)
- `D98EXCMBox12.do.treas.gov` (internal Exchange)
- `ustreasury.onmicrosoft.com` (M365 GCC tenant — federal cloud)

If you see M365 GCC tenant + the agency's `.gov` internal relay + the agency's edge MTA, that's a textbook federal-government path.

### 3. Decode the body

The `text/plain` part is often `Content-Transfer-Encoding: quoted-printable` with `charset="Windows-1252"`. The `text/html` part is usually easier to read in plaintext. Both are base64url-encoded under `body.data`:

```python
import base64, re
def walk(parts):
    for p in parts:
        if p.get('mimeType') == 'text/html' and p.get('body',{}).get('data'):
            return base64.urlsafe_b64decode(p['body']['data']+'==').decode('utf-8','replace')
        if 'parts' in p:
            r = walk(p['parts'])
            if r: return r
    return None

body = walk(m['payload'].get('parts', [m['payload']]))
text = re.sub(r'<[^>]+>', ' ', body)
text = re.sub(r'&nbsp;', ' ', text)
text = re.sub(r'\s+', ' ', text).strip()
print(text)
```

### 4. Federal onboarding pattern recognition (legitimate-vs-phishing)

| Signal | Legitimate federal onboarding | Phishing |
|---|---|---|
| Sender domain | `*.gov` (agencies) or `*.onmicrosoft.com` (M365 GCC tenant routed to .gov) | `gmail.com`, `outlook.com`, lookalike domains (`treassury.gov`, `treasury.support`) |
| DMARC policy on From domain | `p=REJECT` with `dmarc=pass` | Usually none, or `p=none` |
| Reply-All to confirm address | Normal — IT needs the address on the thread for the shipping record | Also common in phish; verify domain before replying |
| PIV card pickup | Real — required for federal badge access | Rarely used; phishers skip the bureaucracy |
| Azure Virtual Desktop / "Temporary Access Pass" (TAP) | Real onboarding for pre-PIV remote work | Impersonated often — verify sender before calling any phone number they give |
| Equipment shipment (MacBook, iPhone, laptop) | Common in CSC / Technology Services onboarding | Common in phish; verify domain + ask for the help desk number via the agency's public site, not the email |
| Inline image signatures / logo embedded in HTML | Often yes (agency seal) | Sometimes — but combined with lookalike domain = phish |
| "Do not unbox until PIV arrives" | Real — PIV is required for initial device setup | Phishers rarely include this kind of operational detail |

### 5. Reply-All etiquette for federal onboarding

If the email is verified legitimate and Max is the new hire:

- **Reply-All is correct** — IT (sender) and the asset management team (one of the Cc recipients) both need the address for the shipping record.
- Include: full street address (no PO boxes; federal shipments require signature), city, state, ZIP, phone for delivery contact.
- If relocating to DC area, include anticipated arrival date — they will coordinate onboarding activities around it.
- Match the tone of the original (formal federal, short, professional) unless Max prefers otherwise.
- Do **not** include the PIV card or any device details until Max has them; the IT team will schedule setup once PIV + MacBook are in hand.

### 6. Tool-output redaction caveat

In some Hermes sessions, the runtime redacts email addresses and phone numbers even when reading the raw JSON. The `Authentication-Results`, `Received`, and `DKIM-Signature` headers are **not** redacted in the same way, so the domain-verification step in (2) still works. If you need the actual recipient address (e.g. to fill a contact in Notion), ask Max to tap the sender in Mail and confirm the visible email address verbally.

## Reference example: Treasury onboarding 2026-06-15

Saved at `/Users/maxpetrusenko/Desktop/treasury_review/msg.json` from message id `19ecbedfe34c7291`.

Key findings captured for the reference session:
- Subject: `Welcome to Treasury - Remote Access and Equipment Setup - 6/15`
- Sender (auth domain): `treasury.gov`, signatory `Arnaldo Carvalho, IT Specialist, Treasury Common Services Center – Technology Services`
- Auth verdict: `dmarc=pass (p=REJECT sp=REJECT dis=NONE) header.from=treasury.gov` + `dkim=pass d=treasury.gov` + `spf=pass` from `164.95.40.40` (ce-extmail3.treasury.gov)
- Path: M365 GCC (`ustreasury.onmicrosoft.com`) → internal `D98EXCMBox12.do.treas.gov` → edge `ce-extmail3.treasury.gov` → Google
- Action requested: Reply-All with mailing address; do not unbox MacBook until PIV card arrives; call Treasury Help Desk for a TAP if AVD access is needed before equipment ships
- Links: all to Microsoft (`apps.microsoft.com`, `aka.ms/macOSWindowsApp`, `learn.microsoft.com`) — no phishy redirects
- IronPort / Sophos scanned, X-ThreatScanner-Verdict: Negative

## Pitfalls

- **Never trust the visible "From:" display alone.** A phisher can set the display name to anything; only DMARC + DKIM + SPF alignment prove the envelope. Always check `Authentication-Results` and look for `p=REJECT` for high-stakes federal senders.
- **Don't use `execute_code` for this on the live MBP unless you've confirmed it's a non-cron session.** Cron mode blocks subprocess. Use `terminal` with `python3 -c` for the decode/parse, or write to a file and parse in a second call.
- **`gws` stdout banners break `json.load`.** Always strip the `Using keyring backend:` prefix or redirect to a file and re-read.
- **Don't assume "Reply All to confirm address" is phishy.** It is the *standard* federal onboarding pattern. The question is whether the *sender* is real — verify domain first.
- **The cut-off "Accessing Treasury Systems" section in screenshots may contain help-desk phone numbers or TAP instructions.** If Max only shows the top of the email, ask for the rest before drafting a reply, so the reply can reference AVD/TAP correctly.
- **"Treasury" is not a single agency.** Different bureaus (IRS, BEP, OIG, Mint, Treasury CSC) all send from `*.treasury.gov` subdomains. The help-desk phone, the asset-management contact, and the PIV-card pickup process vary by bureau. Read the signature block carefully.
- **M365 GCC tenants** (`*.onmicrosoft.com`) for federal agencies are legitimate. They relay through the agency's internal `.gov` infrastructure before hitting the public internet. A `ustreasury.onmicrosoft.com` from header is normal; it's *not* a sign of a personal-account phish.
- **Don't ask Max to "confirm the sender domain" via tap-and-look** when the auth headers already prove it. That's redundant and slows down legitimate onboarding replies. The right time to ask is when `dmarc=none` or `dmarc=pass p=none` — those *don't* prove anything.
