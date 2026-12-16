# Read-only market rumor / account-orbit scan

Use when Max asks for coin/token/market news from specific X accounts and their social orbit, e.g. “Amy related news from @drprofitcrypto or incomesharks or their following/people they follow on X?”

## Goal

Return a compact, source-linked readout of:

- direct recent posts from named accounts
- direct keyword hits from those accounts
- relevant signal from accounts they follow / adjacent CT orbit
- independent web corroboration for factual claims surfaced on X
- a clear read: bullish/bearish/mixed and what would invalidate it

This is read-only. Do not like/reply/follow/post.

## Proven flow

1. Load `x-social-media-ops` and verify account only for read access:
   ```bash
   bird --chrome-profile 'Profile 2' whoami
   ```
2. Inspect Bird command flags before assuming shape if needed:
   ```bash
   bird user-tweets --help
   bird search --help
   bird following --help
   ```
3. Fetch named accounts’ recent tweets:
   ```bash
   bird --chrome-profile 'Profile 2' user-tweets DrProfitCrypto -n 20 --json
   bird --chrome-profile 'Profile 2' user-tweets IncomeSharks -n 20 --json
   ```
4. Search exact account + topic terms. Be careful with ambiguous symbols like `DOT` — add `Polkadot`, `$DOT`, `JAM`, ticker/news terms, and account filters:
   ```bash
   bird --chrome-profile 'Profile 2' search '(Polkadot OR $DOT OR JAM OR TDOT) from:DrProfitCrypto' -n 10 --json
   bird --chrome-profile 'Profile 2' search '(altcoins OR altcoin OR alts OR capitulation OR bounce OR "bull trap") from:IncomeSharks' -n 10 --json
   ```
5. Get author IDs from tweet JSON, then sample their following list to build a bounded orbit:
   ```bash
   bird --chrome-profile 'Profile 2' following --user <authorId> -n 50 --json
   ```
6. Search recent tweets from high-signal followed accounts, not the whole list. Prefer accounts with market relevance and recency; skip unrelated media/government/meme accounts.
7. Corroborate factual X claims with a web/source search. X chatter alone is not enough for ETF/tokenomics/security claims. Scrapling/DDG was enough for the Polkadot scan:
   ```text
   Polkadot removed 63M DOT/year new supply 2.1B hard cap May 2026 TDOT Nasdaq 21Shares
   ```
8. Final answer format for Telegram:
   - “Short version” first.
   - Bullets grouped by direct accounts, orbit, broader news, read/implication.
   - Include X status URLs for important claims: `https://x.com/<author>/status/<id>`.
   - Call out absence explicitly: “no fresh direct $DOT call from the named accounts.”

## Pitfalls

- `DOT` search returns junk: dot-com, dot chart, red dot, green dot, Department of Transportation. Anchor with `$DOT`, `Polkadot`, `JAM`, `TDOT`, and account filters.
- `following` requires numeric user ID; pull it from `user-tweets` author data if `about` does not expose it.
- Bird JSON shapes vary (`list` vs `{tweets: [...]}`). Scripts should normalize both.
- Do not overread old DOT posts from 2022–2025 as current signal. Label age and separate “fresh” from “historical bias.”
- Do not present CT rumors as confirmed news; corroborate with web/source snippets and qualify source quality.
