# Stripe multi-account guard (one machine, several Stripe accounts)

Every Stripe action belongs to ONE named account. Identify it by ID, pass credentials explicitly, and
never let a global default choose for you. This applies to reads too — a `GET` against an account the
user excluded counts as using that account.

## Identify the account before acting

```bash
curl -sS https://api.stripe.com/v1/account -u "$STRIPE_SECRET_KEY:" \
  | python3 -c 'import sys,json; a=json.load(sys.stdin); print(a["id"], (a.get("business_profile") or {}).get("name"))'
```

Assert the printed `id` equals the intended `acct_…`. What is NOT evidence: the key's prefix, the file it
came from, the Doppler secret name, the business display name alone, or two keys sharing their last four
characters. Keys live together under one Doppler project (`api_keys`), so the same project legitimately
holds keys for several Stripe accounts.

## The Stripe CLI: default project and config file

- `~/.config/stripe/config.toml` holds one section per project/account plus a top-level `project-name`.
  A bare `stripe <cmd>` resolves through whichever section the default names — that is **machine-global
  state**, not per-repo state.
- Anything that runs `stripe login` rewrites that file. A subagent lane that decides it needs "the right
  account" will run exactly that, and the next bare command in an unrelated session then hits the wrong
  account. The failure is silent: the command succeeds against the wrong customer.
- Therefore: pass the key on every call (`stripe --api-key "$KEY" <cmd>`), or select the project
  explicitly (`stripe --project-name <name> <cmd>`), and forbid `stripe login` in lane briefs.
- Hand-writing a live key into the file does not work: the CLI answers `(!) Livemode value found for the
  field 'live_mode_api_key' in your config file. Livemode values from the config file will be redacted and
  will not be used.` Restricted (`rk_live_…`) keys written by the CLI's own login flow are the only ones
  it will use, so an account cannot be pinned by editing the file.

## Post-session restore / inspection recipe

Run this after any fan-out, or any session where a global CLI written by you or a lane was in play:

```python
import os, tomllib, glob, hashlib   # read-only
p = os.path.expanduser("~/.config/stripe/config.toml")
cfg = tomllib.loads(open(p).read())
print(list(cfg.keys()), [s for s in cfg if s != "project-name"])   # which accounts are present
print([os.path.basename(x) for x in glob.glob(p + "*") if x != p]) # CLI's own .bak files
```

1. Note the section names and the top-level `project-name` (the account a bare command would hit).
2. Remove all `*_mode_api_key` / `*_mode_pub_key` values from the LIVE file — keep `account_id`,
   `device_name`, `display_name` — and `chmod 600`. The CLI cannot use them anyway, and they are secrets
   sitting in a plain file.
3. Read the timestamped `config.toml.bak.*` copies: they hold whatever accounts were configured at that
   moment. Tell the user which restricted keys exist for each account, with the key's last four characters
   and its expiry, so they can revoke an unapproved one in the dashboard.
4. Report the account IDs involved: which account the work used, and which accounts merely appear in local
   config/backups. For every lane claim in the run, the acceptable evidence is the account ID the key
   resolves to, not the business name and not "it worked".

## Reporting rule

When a session ends with a claim of the form "all of this hit account X", back it with the account ID
returned by the key actually used, plus the resource listing read back from that same account (products,
subscriptions, prices). Naming the business display name is not enough — it is user-editable and can be
identical across accounts.
