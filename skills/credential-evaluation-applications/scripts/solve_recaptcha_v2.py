#!/usr/bin/env python3
"""Solve a reCAPTCHA v2 via the direct 2captcha API and print the token.

Why direct API: the captcha-solver MCP's browser sessions do not persist
between mcporter invocations ("Unknown browser session"), so the MCP can't
solve a captcha that was rendered on a page you are already driving via
Playwright/CDP. The 2captcha token is bound to (sitekey, domain) only, so a
token solved here can be injected into your existing page.

Usage:
    APIKEY=$(doppler secrets get APIKEY_2CAPTCHA --plain -p api_keys -c dev) \
      python3 solve_recaptcha_v2.py SITEKEY PAGEURL

    # or with env:
    APIKEY_2CAPTCHA=... python3 solve_recaptcha_v2.py SITEKEY PAGEURL

Then inject into the page (Playwright):
    page.evaluate("(tok) => { const ta = document.querySelector('#g-recaptcha-response');
        if (ta) { ta.value = tok; ta.dispatchEvent(new Event('input', {bubbles:true}));
                  ta.dispatchEvent(new Event('change', {bubbles:true})); } }", token)
After injection, grecaptcha.getResponse() reports HAVE_RESPONSE and server-side
validation accepts the token.

Polling: ~80s typical for a checkbox v2. Exits 0 with the raw token on stdout.
"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request

def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__, file=sys.stderr)
        return 2
    sitekey = sys.argv[1]
    pageurl = sys.argv[2]
    api_key = os.environ.get("APIKEY_2CAPTCHA") or os.environ.get("2CAPTCHA_KEY")
    if not api_key:
        print("Missing APIKEY_2CAPTCHA (try: doppler secrets get APIKEY_2CAPTCHA --plain -p api_keys -c dev)", file=sys.stderr)
        return 2

    def get(url: str) -> str:
        with urllib.request.urlopen(url, timeout=30) as r:
            return r.read().decode("utf-8", "ignore")

    # Submit the solve task
    q = urllib.parse.urlencode({
        "key": api_key,
        "method": "userrecaptcha",
        "googlekey": sitekey,
        "pageurl": pageurl,
        "json": "1",
    })
    resp = json.loads(get("https://2captcha.com/in.php?" + q))
    if resp.get("status") != 1:
        print("submit error:", resp, file=sys.stderr)
        return 1
    cap_id = resp["request"]

    # Poll until ready
    for _ in range(40):
        time.sleep(10)
        poll = get(f"https://2captcha.com/res.php?key={api_key}&action=get&id={cap_id}&json=1")
        try:
            data = json.loads(poll)
        except json.JSONDecodeError:
            continue
        if data.get("status") == 1:
            print(data["request"])  # the token — stdout only
            return 0
        # status 0 with CAPCHA_NOT_READY -> keep polling
    print("timeout waiting for captcha", file=sys.stderr)
    return 1

if __name__ == "__main__":
    sys.exit(main())
