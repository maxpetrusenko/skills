# Disabled Google account local log review

Use when Max asks why a Google/Gmail account was disabled, especially messages like:

> This account was created or used with multiple other accounts to violate Google’s policies. The account might have been created by a computer program or bot.

Goal: produce an appeal-safe, evidence-separated explanation. Do not overclaim Google’s internal reason.

## Evidence sources to inspect

1. Chrome profile histories
   - `~/Library/Application Support/Google/Chrome/*/History`
   - `~/.gstack/chromium-profile/*/History`
   - Copy SQLite DBs to `/tmp` before querying to avoid locks.
   - Convert Chrome/WebKit timestamps from 1601 epoch to local timezone.
2. Chrome profile metadata
   - `Preferences` next to each `History` DB.
   - Look for `profile.name`, `account_info`, and whether the disabled Gmail appears in multiple profiles or duplicated entries.
   - Redact unrelated emails in output.
3. Hermes identity/state
   - `~/.hermes/state/agent_identity_setup.md`
   - `~/.hermes/.hermes_history`
   - `~/.hermes/state/continuity/actions.jsonl`
   - `~/.hermes/state/continuity/x_interactions.jsonl`
   - `~/.hermes/state/continuity/x_outcomes.jsonl`
   - `~/.hermes/state/continuity/x_post_dedupe.jsonl`
   - `~/.hermes/logs/agent.log`
4. Cron inventory
   - Check which browser/social jobs were enabled, their last run, and whether they were paused.
   - For Max’s X lanes, the relevant signs are replies/follows/posts, `x.com/account/access`, Cloudflare “Just a moment...”, verify-email flows, X rate-limit failures, and auth-blocked outcomes.
5. Google API usage
   - Search scripts/logs for `googleapis`, `gmail`, `drive`, `calendar`, `takeout`, `scrape`, `scrap`, etc.
   - Separate installed examples/tools from actual executed account activity.

## Minimal browser-history probe

```python
import datetime, glob, json, os, shutil, sqlite3, tempfile, urllib.parse
from zoneinfo import ZoneInfo

ET = ZoneInfo('America/New_York')
WEBKIT_EPOCH = datetime.datetime(1601, 1, 1, tzinfo=datetime.timezone.utc)

def ch_to_local(micros):
    return (WEBKIT_EPOCH + datetime.timedelta(microseconds=int(micros))).astimezone(ET)

def redact_url(url):
    p = urllib.parse.urlsplit(url)
    keep = []
    for k, v in urllib.parse.parse_qsl(p.query, keep_blank_values=True):
        kl = k.lower()
        if kl in {'service', 'flowname', 'flowentry', 'app_domain'}:
            keep.append((k, v[:80]))
        elif kl == 'continue':
            cp = urllib.parse.urlsplit(v)
            keep.append((k, (cp.netloc + cp.path)[:80] if cp.netloc else v[:80]))
        elif kl == 'email':
            keep.append((k, '[email]'))
    return urllib.parse.urlunsplit((p.scheme, p.netloc, p.path, urllib.parse.urlencode(keep), ''))

paths = []
for base in [os.path.expanduser('~/Library/Application Support/Google/Chrome'), os.path.expanduser('~/.gstack/chromium-profile')]:
    paths += glob.glob(os.path.join(base, '*', 'History')) + glob.glob(os.path.join(base, 'History'))

start = datetime.datetime(2026, 5, 2, tzinfo=datetime.timezone.utc)
end = datetime.datetime(2026, 5, 5, tzinfo=datetime.timezone.utc)
start_ch = int((start - WEBKIT_EPOCH).total_seconds() * 1_000_000)
end_ch = int((end - WEBKIT_EPOCH).total_seconds() * 1_000_000)
needles = ['signin/speedbump/disabled', 'challenge/recaptcha', 'challenge/ipp', 'challenge/pk', 'account/access', 'just a moment', 'i/flow/login', 'servicelogin', 'gmail']

for path in sorted(set(paths)):
    if not os.path.exists(path):
        continue
    tmp = tempfile.NamedTemporaryFile(delete=False).name
    try:
        shutil.copy2(path, tmp)
        con = sqlite3.connect(tmp)
        rows = con.execute('''
            select visits.visit_time, urls.url, urls.title
            from visits join urls on urls.id = visits.url
            where visits.visit_time between ? and ?
            order by visits.visit_time
        ''', (start_ch, end_ch)).fetchall()
        hits = []
        for visit_time, url, title in rows:
            low = ((url or '') + ' ' + (title or '')).lower()
            if any(n in low for n in needles):
                hits.append((ch_to_local(visit_time).strftime('%Y-%m-%d %H:%M:%S %Z'), (title or '')[:100], redact_url(url or '')))
        if hits:
            print('\n##', path)
            for h in hits[-50:]:
                print('-', *h, sep=' | ')
    finally:
        try:
            os.unlink(tmp)
        except OSError:
            pass
```

## Interpretation discipline

Evidence-backed language:

- “Local logs show repeated Google verification / unusual-activity / disabled-account pages.”
- “Local logs show this account was used as an agent/service identity.”
- “Local browser history shows heavy public-site automation in a gstack/Chromium profile associated with the account.”
- “Local logs do not show scraping of Gmail/Drive/Calendar/Google account data.”

Avoid overclaims:

- Do not say “Google disabled it because X.” Say “X is a plausible trigger; Google’s internal linkage is not visible locally.”
- Do not say “no policy was violated.” We cannot know Google’s internal policy decision.
- Do not say “no automation.” If Hermes/gstack/browser lanes were active, say automation was present but characterize its scope accurately.
- Do not say “no scraping anywhere” unless you actually searched the relevant logs. Safer: “No scraping of Google services/private data found in reviewed local logs.”

## Appeal-safe wording shape

Use a concise, contrite, factual appeal:

> This account was created as a separate work/agent identity for my own local automation experiments. It was used on my own Mac to sign in to services such as Gmail, GitHub, OpenAI/Google Labs, and X. The automation was limited to browser navigation and drafting/posting a small number of public social replies/posts from the account. It was not used to scrape Google services, collect private data, send spam through Gmail, or access other users’ data.
>
> I understand the activity may have looked automated because I used a local browser automation tool and encountered repeated verification challenges. I have paused the social automation jobs, will keep the account under manual review, and will avoid using this Google account for browser-driven public social automation going forward. Please review and restore the account if possible.

## 2026-05-04 field note

In the `max.petrusenko.agent@gmail.com` incident, the useful distinction was not “scraping vs no scraping” in general. It was:

- no evidence of scraping Google services/private data in reviewed local logs;
- strong evidence of browser/social automation using the Google account as an agent identity;
- repeated Google recaptcha/passkey/unusual-activity/disabled pages;
- repeated X `account/access`, verify-email, and Cloudflare pages;
- X rate-limit/auth-block outcomes in local continuity ledgers.

The report was saved at `/Users/maxsmacmini/.hermes/reports/google-account-disabled-log-review-2026-05-04.md`.