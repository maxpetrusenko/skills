# System-design (HLD) rounds: skeleton + the canonical URL-shortener answer

The high-level design round is a different class from the LLD/published-spec round and from schema drills:
there is no code, the score is structure, numbers, and whether the data model and API survive scrutiny.

## The eight blocks, in order (35-40 min)

| Min | Block | What must come out of it |
| --- | --- | --- |
| 0-3 | Restate + assumptions | one line of problem, then the three numbers you are assuming; invite correction |
| 3-8 | Functional requirements | 4-6 bullets, then 3 explicit out-of-scope items, and a nod before designing |
| 8-14 | Entities and relations | 4-6 tables, cardinality named, no columns yet |
| 14-19 | API contracts | table: method, path, auth, success, failure |
| 19-27 | Happy path | write path then read path, naming the store at every hop |
| 27-32 | Scale | ONE bottleneck and ONE fix for it |
| 32-36 | Failure modes | 2-3: what breaks, what the user sees, how it is detected |
| 36-40 | Numbers and growth | SLO, p99, and what changes first at 10x |

Rules that hold across every HLD prompt:

- **Lead with the three numbers** (writes/s, reads/s, retention). Every later decision is justified by them, and
  stating them converts "you assumed" into "we agreed".
- **One bottleneck, one fix.** Naming five things that could break reads as having decided nothing.
- **The data model is the part they actually grade.** API design is cheap; a code column without a uniqueness
  constraint, or a click row on the link record, is what gets picked apart.
- **Say the out-of-scope list.** Unowned scope is where candidates invent features and lose the point.

## Entity filter for HLD

Four tables is a complete answer for most prompts. Ask of every candidate table: does a row of it carry its
own lifecycle, or is it an attribute of something else? Then name the cardinality out loud (1-N, N-N with
attributes = a table of its own).

| Role | Usually |
| --- | --- |
| Actor | `users` |
| Credential | `api_keys` (hashes only, never the key) |
| The core object | one table, one unique business key |
| High-volume facts | separate table, partitioned, written off the hot path |

## Worked example: URL shortener

### Assumptions to state (do the arithmetic out loud)

100M new links/day ≈ 1.2k writes/s · reads 100:1 ≈ 115k redirects/s · 5-year retention · ~500 B per link row
→ ~18 TB/yr of links. Clicks are their own partitioned table, never a counter column on the link.

### Schema (this DDL executed on Postgres 14; the constraints were proven by insertion, not by reading)

```sql
create table users (
  id uuid primary key default gen_random_uuid(),
  email text not null,
  created_at timestamptz not null default now()
);
create unique index users_email_uniq on users (lower(email));

create table api_keys (
  id bigserial primary key,
  user_id uuid not null references users(id) on delete cascade,
  key_hash bytea not null unique,
  revoked_at timestamptz
);

create table links (
  id bigserial primary key,
  code text not null unique check (code ~ '^[0-9A-Za-z]{4,16}$'),
  long_url text not null check (long_url ~ '^https?://' and length(long_url) <= 2048),
  user_id uuid references users(id) on delete set null,
  idem_key text,
  created_at timestamptz not null default now(),
  expires_at timestamptz,
  deleted_at timestamptz,
  unique (user_id, idem_key),
  check (expires_at is null or expires_at > created_at)
);
create index links_live_code on links (code) where deleted_at is null;

create table clicks (
  id bigserial, link_id bigint not null references links(id) on delete cascade,
  clicked_at timestamptz not null default now(),
  country char(2), referrer text, ua_hash bytea, ip_hash bytea,
  primary key (id, clicked_at)
) partition by range (clicked_at);
```

### Decisions to defend (each one is the scored sentence)

| Decision | Why |
| --- | --- |
| `code` unique, soft delete, never reused | a recycled code silently redirects old traffic to a new owner — link hijack |
| `check (code ~ '^[0-9A-Za-z]{4,16}$')` | kills path traversal and case-collision on case-insensitive CDNs |
| `check (long_url ~ '^https?://')` | blocks `javascript:` / `data:` open-redirect payloads |
| `unique (user_id, idem_key)` | a client retry returns the original link instead of minting a second code |
| clicks partitioned by `range(clicked_at)` | stats stay on hot partitions; retention drops a partition instead of deleting rows |
| `ip_hash` / `ua_hash`, not raw | analytics without storing PII |
| 307 + short CDN TTL, never 301 | 301 is cached forever: no stats, no revocation |

### API table

| Method | Path | Auth | Success | Failure |
| --- | --- | --- | --- | --- |
| POST | /v1/links | API key + Idempotency-Key | 201 {code, short_url} | 400 blocked URL, 409 code taken |
| GET | /{code} | none | 307 Location | 404 (unknown AND expired — same response, do not leak existence) |
| GET | /v1/links/{code} | owner | 200 metadata | 404 |
| DELETE | /v1/links/{code} | owner | 204 soft delete | 404 |
| GET | /v1/links/{code}/stats | owner | 200 aggregates | 404 |
| POST | /v1/keys | session | 201 {key} once, hash stored | 429 |

### Read and write path

    read : code → cache (code→long_url, negative cache for misses) → links_live_code index → 307 + max-age=60
           → click event to a queue, never a synchronous insert
    write: validate → code = base62(counter), 7 chars ≈ 3.5T keys → INSERT, retry once on unique violation
           → write-through cache

### Verified evidence to quote

Run these and quote the rejection, not the claim: duplicate email in different case, illegal code characters,
`javascript:` URL, `expires_at` before `created_at`, duplicate code, and the same idempotency key twice. Also
quote the positive path (create → 307 → one click row). Use `psql -v ON_ERROR_STOP=1` — without it psql keeps
going after a failed statement and exits 0, which reads as a green run.

Traps that come up while proving it:

- A unique `(user_id, idem_key)` does not constrain anonymous rows; NULLs are distinct. Test the constraint with
the owner column set, or use a partial index, and never claim a rejection you did not see.
- `citext` is often not installed: use `text` plus a unique index on `lower(email)`.
- A partitioned table rejects inserts until a partition exists ("no partition of relation ... found for row"),
  so create a DEFAULT partition or pre-create the range.
- Expiry validation belongs in the handler as a 400; the DB check is the second line of defence, and a raw
  constraint violation escaping as a 500 is a defect, not a hardening.

### Five closing lines

1. The read path is cache-first, so the redirect rate lands on the cache and Postgres only sees misses.
2. Codes are immutable and never reused; soft delete protects old links from being hijacked.
3. Clicks are async and partitioned — the redirect never waits on analytics.
4. 307 plus a short CDN TTL keeps revocability and stats, which 301 destroys.
5. At 10x the first thing that breaks is code allocation, not reads: pre-allocate counter ranges instead of
   retrying random collisions.
