---
name: external-state-invariant-gates
description: "Use when a critical invariant lives outside git."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [invariants, gates, cloudflare, dns, ci, drift, verification]
    related_skills: [verifying-delegated-work, correctness-audit, public-web-property-ops, structured-data-ci-gate]
---

# External-state invariant gates

## Trigger

Use when something load-bearing about your infrastructure exists **only outside the
repository** — a Cloudflare account ruleset, a DNS record, a redirect list, a zone setting,
a firewall rule, a bucket policy — such that nothing in git records it, no test covers it,
and nothing fails when it is deleted.

The tell: you can make the change, verify it live, and still be unable to answer "where does
this live, and what would notice if it disappeared?" If the answer is "nowhere" and
"nothing", you need a gate.

## The pattern

1. **Encode the invariant as a read-only check in the control-plane repo**, not in a project
   repo, when it spans more than one project.
2. **Prove the check can FAIL.** A gate that cannot fail is worse than no gate: it launders
   silence into confidence. Reproduce at least the failure modes you claim to catch and
   record the exact commands and exit codes as durable proof.
3. **Make it refuse, not pass, when it cannot verify.** Missing credentials must be a distinct
   non-zero exit ("cannot verify"), never a green run that verified nothing.
4. **Guard the exemption list against widening.** If the invariant has an allowlist (kinds,
   hosts, paths that are exempt), a name that *looks* like it should be covered but is not on
   the list should be an ERROR, not a quiet pass. Otherwise the escape hatch is one careless
   addition away.
5. **Document the recovery recipe in-repo**, next to the check: the exact API calls to
   recreate the thing. An undocumented invariant that gets deleted is unrecoverable in
   practice even when it is technically reconstructible.
6. **Run it where the credentials are.** CI usually has no cloud credentials; a scheduled job
   on a host that does is the honest enforcement surface. Say which one runs it and how often.

## The distinction that matters

A gate that reports "nothing changed" and a gate that *checked* are different. So are
"the value is present" and "the value is effective" — layered config means the first value
wins, and a later drop-in can be completely inert while reading as configured.

## Worked instances

**Duplicate-host canonicalization (Cloudflare Pages).** Every Pages project is reachable at
`<project>.pages.dev` serving the same bytes as its custom domain, forever — it cannot be
deleted while the project exists. With 7 projects that is 7 duplicate-indexable hosts. Fixed
once at the account level (one Bulk Redirect list + one rule in the `http_request_redirect`
phase entrypoint, `include_subdomains` covering branch previews) rather than per project, and
gated by a read-only check that asserts rule, list, entry count and every mapping. No project
repo can hold this: it spans the account.

**A zone redirect rule that was inert.** A hostname that is ALSO a Pages custom domain never
reaches zone-level redirect rules — the binding intercepts first, so the rule reports success
and never fires. The fix was removing the Pages custom-domain binding so the rule could fire.
Order matters, and "the rule exists" was not evidence that it worked.

**A published floor enforced by the generator.** A price floor that existed only as a comment
in config erodes. Enforced in the generator: a tier whose `kind` is in the floor's
`applies_to` and whose value is below the floor is a hard exit with the output files NOT
written. Paired with the anti-widening guard (a kind whose name contains the practice word
but is missing from `applies_to` is a *different* non-zero exit), so the exemption cannot be
widened by accident.

## Claim scope: the companion failure

When one surface is generated from a config and a sibling surface is hand-authored, a claim
that speaks for the whole DOMAIN is usually false. Two real instances on one property:
"no price below $X is published ... in any city" while a hand-authored page published a
lower one; then, after introducing a legitimately-exempt lower figure, the re-worded claim
became false a second time. **Scope every claim to what the config actually controls**
("in this guide"), keep it assertive, and re-check it whenever you add a kind or a figure.
Scope it — never weaken it into vagueness.

Check the claim against the sibling surfaces before publishing:

    for u in <hand-authored surfaces>; do curl -s "$HOST$u" | grep -o '\$[0-9][0-9,]*' | sort -u; done

## Verifying a change to generated content

Capture the rendered output BEFORE the change, then compare token multisets after. This
separates "wording changed" from "a value moved", which is the thing that actually matters:

    curl -s "$URL" > /tmp/before.html
    # ...change, deploy...
    curl -s "$URL?cb=$RANDOM" > /tmp/after.html
    python3 - <<'PY'
    import re, collections
    f = lambda p: collections.Counter(re.findall(r'\$[0-9][0-9,]*', open(p).read()))
    a, b = f('/tmp/before.html'), f('/tmp/after.html')
    print({k: (a.get(k, 0), b.get(k, 0)) for k in set(a) | set(b) if a.get(k, 0) != b.get(k, 0)})
    PY

Expected additions only for genuinely new values. Note the trailing comma is part of the
token, so one number appears under two keys — compare families, not keys.

## The silent-non-publish trap

A gate that fails BEFORE a deploy step does not block the merge — it blocks the SHIP. The
result is a page committed to main and never live, and a served `sitemap.xml` that disagrees
with the repository. **If a merged change is not live, check the pre-deploy gates before
the deploy.** A live-vs-repo diff is the cheap detector:

    diff <(curl -s $HOST/sitemap.xml | grep -o '<loc>[^<]*') <(grep -o '<loc>[^<]*' sitemap.xml)

Wire the generators' own `--check` modes into CI so this cannot recur silently.

## Pitfalls

1. Trusting an absence check performed in the wrong place. `ls ~/actions-runner` as `root`
   found nothing while two runners were running from `/opt/actions-runner` under a different
   user and systemd unit names. **Before reporting a thing does not exist, say where you
   looked** — and prefer the service's own registry (its systemd units, its API, its CLI)
   over a filesystem guess.
2. Treating a live 200 as proof the invariant holds. Check the effective routing (status AND
   `Location`), because "serves content" and "redirects canonically" look identical to a
   careless probe.
3. Binding a new mechanism to a target before proving the target executes. A new runner must
   run a real job before any workflow points at its label; otherwise every build stops.
4. Forgetting that a second mechanism makes the first unreachable. Once an edge-level rule
   pre-empts a request, an in-app or per-project handler for the same case is dead code that
   still costs latency and adds a failure surface. Retire it, and leave a comment naming
   where the live mechanism actually is.
