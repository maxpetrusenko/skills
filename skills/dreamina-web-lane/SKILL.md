---
name: dreamina-web-lane
description: Use when driving Dreamina's web composer or credits.
version: 1.0.0
tags: [dreamina, capcut, seedance, video-generation, browser-automation]
---

# Dreamina web lane

Dreamina is a UI product with no public API, so the lane is: keep a logged-in browser profile on
CDP and drive the composer with Playwright. Everything below was measured 2026-09-20, not read from
docs.

## Reuse the login instead of re-authenticating

Cookies alone are NOT enough. Exporting cookies to a Playwright `storage_state` (decrypt with the
browser's `Brave Safe Storage` / `Chrome Safe Storage` keychain key, PBKDF2-SHA1 saltysalt 1003
iterations, AES-128-CBC, IV = 16 spaces) imports fine and the page still renders "Sign in to start
creating" — the SPA needs its localStorage state too.

What works is a profile copy driven over CDP with the real browser binary, so the browser decrypts its
own cookies:

    DIR=~/.hermes/browser-profiles/dreamina-brave
    mkdir -p "$DIR/Default"
    rsync -a --exclude 'Cache' --exclude 'Code Cache' --exclude 'GPUCache' --exclude 'ShaderCache' \
      --exclude 'Service Worker/CacheStorage' --exclude 'Service Worker/ScriptCache' \
      "$HOME/Library/Application Support/BraveSoftware/Brave-Browser/Default/" "$DIR/Default/"
    cp "$HOME/Library/Application Support/BraveSoftware/Brave-Browser/Local State" "$DIR/"
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser" \
      --user-data-dir="$DIR" --profile-directory=Default --remote-debugging-port=9334 \
      --no-first-run --no-default-browser-check "https://dreamina.capcut.com/ai-tool/home?type=video"

Then drive `http://127.0.0.1:9334` with `playwright.sync_api.connect_over_cdp`. Re-login is only
needed when cookies expire; log in inside that window and the copy stays authenticated. The user's
normal browser is untouched because the copy is a separate `--user-data-dir`.

## Which account is this, and is it paid?

The plan lives on the Dreamina *account*, not the browser profile, and one Chrome profile can hold several
Google identities. Identity facts established the hard way:

- The mini's `Profile 3` ("maxs") is signed into `max.petrusenko.agent@gmail.com` *and*
  `max.petrusenko@gmail.com`. Dreamina's session on it (uid `7310251532946539526`, nick "Max Petrusenko")
  belongs to **max.petrusenko@gmail.com**: the account's `create_time` 1702050598 = 2023-12-08 15:49 UTC
  matches CapCut's own welcome mails addressed to max.petrusenko@gmail.com, and OAuth-picking that exact
  Google row lands on this same uid.
- That account has **no plan**: `commerce/v1/subscription/user_info` → `flag:false`, `product_id:""`,
  `is_first_subscribe:true`; `commerce/v1/benefits/user_credit` → `vip_credit 0, purchase_credit 0,
  gift_credit 216` (120 of it expiring within the day). The sidebar chip carries class `non-vip-u3A8d3`
  whenever it is not the paid account, on both machines.
- No CapCut/Dreamina purchase receipt exists in the main Gmail. If Max says he subscribed, the purchase is
  on some other identity or never completed — check the mailbox before re-litigating the browser.
- To switch identity properly run `python3 tools/dreamina/google_login.py --email <gmail>`: it drops the
  CapCut cookies, presses Sign in, "Continue with Google", clicks the `[data-identifier="<email>"]` row,
  answers the consent screen, and prints the resulting uid + credit chip. Clicking the avatar does *not*
  switch accounts (it navigates to the profile page), and the sidebar Upgrade chip does not open the
  subscribe page either.
- Reading the truth from the DOM alone is unreliable (the credit chip renders empty while the app is
  loading or signed out). `cdp.py capture --pattern 'user_info|user_credit|subscription'` reads the app's
  own XHR responses — that is the authoritative view, server-side.

## Which video lanes can actually roll</parameter>
</invoke>

Verified on both machines, 2026-09-20. Every "the automation is broken" symptom on this project so far
has been an account or environment limit, not a selector:

| lane | state | evidence |
|---|---|---|
| Dreamina web, any model | **plan-gated** | free account (uid 7310251532946539526), 216 credits: a Generate press at 2.5/480p/85cr and at 2.0 Fast/720p/40cr both answer with the plan modal, `vip_popup is_vip:0 user_subscribe_type:free`, commerce resource_positions `dreamina_payment_retention_popup` / `dreamina_subscribe_page_v2` / `dreamina_exit_retention_popup`; no generate call, no charge |
| Higgsfield CLI | **plan-gated** | `hf` 1.1.26 authed as max.petrusenko@gmail.com, free plan, 8 credits (10 registration, 2 spent on a nano-banana). `generate cost` quotes fine — seedance_2_0_mini 480p/5s = 2.5, 720p/5s = 5; seedance_2_5 480p/5s = 15, 720p/5s = 35; kling3_0_turbo and grok_video 5s = 7.5 — but `generate create` answers `{"error_type":"job_minimum_basic_plan_required"}` |
| Google Veo, key in `~/.hermes/.env` | **live** | `GET /v1beta/models` returns veo-3.1-{standard,fast,lite}-generate-preview, all predictLongRunning; lane 23 already produced 9 clips at 1080x1920, 24 fps, 8 s. lite 720p is $0.05/s, so an 8 s roll is about $0.40 |

A Higgsfield CLI that answers "request failed (no response received)" is not an auth problem: this shell
exports HTTP(S)_PROXY=http://<cred>@127.0.0.1:14322 and the Go binary honours it. Run CLI and API calls
through `env -u HTTP_PROXY -u HTTPS_PROXY -u ALL_PROXY`; homebrew python also needs a CA file there
(`/etc/ssl/cert.pem`) or it dies on CERTIFICATE_VERIFY_FAILED.

Scripts: `scripts/hf_fire_test_roll.sh` (quote, submit, download on the Higgsfield lane),
`scripts/veo_test_roll.py` (dry-run until `--go`, Veo lane), `tools/dreamina/cdp.py` (raw-CDP driver for
when Playwright's connect_over_cdp refuses a real Chrome session — "Browser context management is not
supported").

## Headed Chrome on a remote Mac, driven from an ssh session

Real Chrome only decrypts its own cookies inside the user's GUI session, and a visible window needs
WindowServer. Over ssh both fail: `launchctl asuser` needs root, a bare exec aborts with
`errKCInteractionNotAllowed` then `bad_optional_access`, and `open -na` alone from the ssh session
produces no process. The working recipe needs no root:

1. Copy the signed-in profile *keeping Chrome's own layout*: a real `Profile N` directory next to an
   unmodified `Local State`. Hand-written Local State entries (a synthesized `info_cache` for
   `Default`) make Chrome abort on launch.

       DST=~/.hermes/browser-profiles/<name>
       mkdir -p "$DST/Profile 3"
       rsync -a --exclude 'Cache' --exclude 'Code Cache' --exclude 'GPUCache' --exclude 'ShaderCache' \
         --exclude 'Service Worker/CacheStorage' --exclude 'Service Worker/ScriptCache' \
         "$HOME/Library/Application Support/Google/Chrome/Profile 3/" "$DST/Profile 3/"
       cp "$HOME/Library/Application Support/Google/Chrome/Local State" "$DST/"

2. Launch it through a LaunchAgent that runs `/usr/bin/open`, not Chrome itself — bootstrap into your
   own gui domain (no root needed) and let LaunchServices give Chrome a real app context:

       ProgramArguments = /usr/bin/open -na /Applications/Google Chrome.app --args
         --user-data-dir=$DST --profile-directory=Profile 3 --remote-debugging-port=9444 <url>
       launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/<label>.plist
       launchctl kickstart -k gui/$(id -u)/<label>

   `launchctl` exec'ing the Chrome binary directly still aborts; going through `open` is the part that
   matters.

3. From the operator machine: `ssh -f -N -L 9444:127.0.0.1:9444 <host>`, then connect Playwright to
   `http://127.0.0.1:9444`.

Proof of life: `lsof -nP -iTCP:9444 -sTCP:LISTEN` plus a `page` target for the site in
`curl -s 127.0.0.1:9444/json/list`. The window title may name another profile, since the copy keeps
the source profile's display name.

Composer quirks specific to this layout: the credit price cell renders empty while the submit button
is in its collapsed state, so read the cost from a broad `[class*=credit]` scan and take the
`"N M"` discounted/original pair, skipping the balance cell; and `--dry-run` probes that still click
the settings chip do change the ratio, so a later run sees it already applied.

Keychain notes: on macOS, a non-GUI (ssh) session cannot read the Safe Storage key —
`security find-generic-password -w -s "Chrome Safe Storage"` returns rc=36
(errSecInteractionNotAllowed). Launching a copy on a remote Mac therefore needs
`launchctl asuser <uid>` to inherit the GUI session.

## Attaching a reference image (the picker is not a file input)

The composer's `+` tile does **not** use `<input type="file">`. Dreamina calls the File System Access
API, so `DOM.querySelector('input[type=file]')` finds nothing and `Page.fileChooserOpened` arrives with
`{"mode":"selectMultiple"}` and **no `backendNodeId`** — every CDP-native upload route dead-ends.
What works (in `cdp.py pickfile` / `eval-file`):

1. Build a `File` inside the page from the image bytes and stub the picker to return it:

       const bin = atob(b64); const arr = new Uint8Array(bin.length);
       for (let i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);
       const file = new File([arr], "ref.jpg", { type: "image/jpeg" });
       const handle = { kind: "file", name: "ref.jpg", getFile: async () => file };
       window.showOpenFilePicker = async () => [handle];

2. Click the `+` tile (`click 389 263` in the default 9:16 layout). The app consumes the handle and
   renders a `blob:` thumbnail in the tile — that thumbnail is the proof, not the click.

The file only needs to exist on the machine running Chrome (here the mini, `/Users/maxsmacmini/...`).
Copy it over with scp; the browser cannot see the operator machine's paths.

## Typing into the composer without losing the turn

- There are **two** `div.tiptap.ProseMirror` editors on the page even in one mode; the second is hidden and
  `innerText` on the first is the one that matters. Set text with `Input.insertText` after clicking the
  visible editor.
- `document.execCommand("insertText", ...)` writes DOM text that **ProseMirror's state never sees**: the
  read-back shows your characters but the submit arrow stays disabled and the click silently no-ops. Use it
  only for `selectAll`+`delete` to clear, never to fill.
- A stable tell for "the app accepted the prompt": the prompt is 2.5-3 k chars, the toolbar price is
  readable, and the submit arrow is enabled. If the editor is back to its placeholder length (40 chars for
  images, 136 for video) right after a click, the click consumed nothing.
- The model's **duration pill is a slider popover, not a text control** (measured on Seedance 2.5, 2026-09-20):
  clicking the pill toggles a popover reading `Total duration 0 5 10 15 20 25 30 s`; the rail is
  `[class*=slider-wrap]` at x 942 width 254, the handle is `[class*=lv-slider-button]`, and
  `seconds = (click_x - 942) * 30 / 254`. Seconds 0-4 are disabled (a shaded
  `slider-disabled-range` segment), step labels sit at y+22. Click the rail at the target x, then read the
  pill back to confirm — a click on the pill only opens/closes the popover. On Seedance 2.0 Fast the same
  pill never rendered a popover to these clicks, so treat that model's cap as unverified, not fixed.
  Price follows the pill immediately: 2.5 at 5 s = 185 cr, 13 s = 481 cr, 24 s = 888 cr (37 cr/s).

## Read the cost before every roll

| resolution | 5 s | credits/second |
|---|---|---|
| 480P | 85 | 17 |
| 720P | 185 | 37 |
| 1080P | 455 | 91 |

Linear in seconds (720P: 5 s = 185, 30 s = 1,110). The cost lives in the composer as
`[class*=credit-price-display]`; read it, compare against the balance shown next to `Upgrade`, and
refuse to submit when you cannot read it.

Dreamina costs roughly 4-6x Higgsfield per generated second at equal resolution
($0.009/credit steady state vs $0.036/s at 480p, $0.084/s at 720p, $0.144/s at 1080p). Do not
promise it as a cheap draft lane.

## Pitfalls that eat turns

- **The credit cell is a paywall button.** Clicking the balance, or pressing Generate on a free
  account, opens the plan modal, which then swallows composer clicks: ratio/resolution chips stop
  responding and `elementFromPoint` at the submit arrow returns modal text. Press Escape, then verify
  the arrow is the top element before doing anything else.
- **Submit is `button[class*=submit-button]`**, the last child of `[class*=toolbar-actions]`, 32x32,
  immediately right of the price span. Clicking the centre of `toolbar-actions` hits the gap and does
  nothing. The header tab labelled "Generate" is not the submit control.
- **Free accounts cannot generate Seedance 2.5 at any resolution.** A Generate press emits
  `{"event":"vip_popup","params":{"is_vip":0,"user_subscribe_type":"free"}}` and
  `right_auth_failed_details` telemetry and renders nothing. Check the account state first: the
  composer's credit cell carries a `non-vip` class when the account is free.
- The prompt editor is a TipTap ProseMirror `div[contenteditable=true]`; setting `innerText` plus an
  `input` event works, but verify the length afterwards — there are two editors on the page and the
  wrong one looks identical.
- Unattended clicks race the render: wait ~2 s after opening a settings popover before clicking an
  option, or the option is not in the DOM yet and the pick silently no-ops.

## Working scripts

`tools/dreamina/` in the youtube-video-pipeline repo: `cookie_export.py` (cookie read/export),
`composer_probe.py`, `matrix_probe.py` (cost matrix), `set_and_submit.py` (set ratio + submit with a
cap), `cdp_eval.py`, plus the raw-CDP set used here: `cdp.py` (now with `pickfile` / `file-inputs` /
`setfile` / `text` / `click` / `eval` / `capture` / `shot`), `set_prompt.py`, `price_probe.py`
(reads per-model credit price off the model list), `google_login.py` (identity switch).

Per-model reads, 2026-09-20, 9:16: Seedance 2.0 Fast 40 cr / 5 s (15 s cap), Seedance 2.0 85 cr / 5 s,
Seedance 2.5 185 cr / 5 s (30 s cap, faces supported). The 2.0 family states "Real human faces are not
supported" in the model list, which makes it the right lane for instructional footage where the face is
not the subject — and the wrong lane for a presenter-led face beat. Python with Playwright lives at `/Users/maxpetrusenko/.browser-use-env/bin/python`.
Run them with `CDP_URL=http://127.0.0.1:9334`.
