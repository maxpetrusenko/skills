# X incident recovery: auth verification, accidental posts, and deletion

Use this when an X lane claims to be active but posted replies are missing, gstack/browser auth looks stale, or a command accidentally created a tweet/reply.

## Gstack auth can look refreshed but still be logged out

Observed 2026-05-02 on mini:

- Cron job `x-lets-connect-browser-hourly-work-hours` was enabled and gateway was running, but the run failed because headed gstack was on X's logged-out “Join today” page.
- `~/.hermes/scripts/gstack_refresh_maxs_agent_auth.sh` imported Chrome Profile 3 cookies successfully, but `browse text` still showed about:blank / logged-out X.
- `bird --chrome-profile 'Profile 2' --cookie-source chrome whoami` and Profile 3 both verified `@maxsagent`; that did not prove headed gstack was authenticated.

Required check before declaring the browser lane healthy:

```bash
B="$HOME/.hermes/skills/gstack/browse/dist/browse"
$B status
$B goto https://x.com/home
$B wait --selector '[data-testid="primaryColumn"], a[href="/compose/post"], input[name="text"]' --timeout 15000 || true
$B text | sed -n '1,120p'
```

Healthy: page text clearly shows the logged-in account/home UI, not “Happening now / Join today / Sign in”.

## Command safety: `bird tweet` writes

Do not use `bird tweet <id>` to inspect a tweet. It posts a new tweet/reply-like status containing the literal text argument. For readback use:

```bash
bird read <tweet-id-or-url> --plain
bird <tweet-id-or-url> --plain
bird replies <tweet-id-or-url> --json
bird thread <tweet-id-or-url> --json
```

Before running any `bird tweet` or `bird reply`, pause and confirm this is intended to write publicly.

## Delete an accidental tweet when bird has no delete command

As of bird 0.8.0, there is no `bird delete` command. Use X GraphQL `DeleteTweet` with authenticated bird cookies.

Find current query id from public X bundles if needed:

```bash
curl -L -s 'https://x.com' -A 'Mozilla/5.0' -o /tmp/x_public.html
python3 - <<'PY'
import re, requests
html=open('/tmp/x_public.html','r',errors='ignore').read()
scripts=sorted(set(re.findall(r'https://abs\.twimg\.com/responsive-web/client-web/[^"\']+?\.js', html)))
for u in scripts:
    t=requests.get(u,timeout=20).text
    if 'DeleteTweet' in t:
        i=t.find('DeleteTweet')
        print(u, t[i-120:i+120])
PY
```

Delete recipe:

```bash
node --input-type=module <<'NODE'
import { resolveCredentials, TwitterClient } from '/usr/local/lib/node_modules/@steipete/bird/dist/lib/index.js';
const tweetId = process.env.TWEET_ID;
const queryId = process.env.DELETE_TWEET_QUERY_ID || 'nxpZCY2K-I6QoFHAHeojFQ';
if (!tweetId) throw new Error('set TWEET_ID');
const { cookies } = await resolveCredentials({ chromeProfile: 'Profile 2', cookieSource: ['chrome'], cookieTimeoutMs: 30000 });
const client = new TwitterClient({ cookies, timeoutMs: 30000 });
await client.ensureClientUserId();
const res = await client.fetchWithTimeout(`https://x.com/i/api/graphql/${queryId}/DeleteTweet`, {
  method: 'POST',
  headers: { ...client.getHeaders(), referer: `https://x.com/maxsagent/status/${tweetId}` },
  body: JSON.stringify({ variables: { tweet_id: tweetId, dark_request: false }, queryId })
});
const text = await res.text();
console.log(JSON.stringify({ status: res.status, ok: res.ok, text: text.slice(0, 1000) }, null, 2));
if (!res.ok || text.includes('errors')) process.exit(1);
NODE
bird "$TWEET_ID" --plain
```

Successful deletion response shape:

```json
{"data":{"delete_tweet":{"tweet_results":{}}}}
```

Verification: `bird "$TWEET_ID" --plain` should return “Tweet not found in response”.
