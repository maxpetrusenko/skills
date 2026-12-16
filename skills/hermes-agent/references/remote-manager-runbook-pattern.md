# Remote Hermes manager runbook pattern

Use this when Max asks that a remote Hermes instance “has a manager” for a project, domain, repo, or operational area.

## Pattern proven on 2026-04-30

Task: make Hermes on `ssh mini` know where `maxpetrusenko.com` is hosted and how it deploys.

Actions that worked:

1. Verify the remote host and Hermes manager layout:
   ```bash
   ssh -o BatchMode=yes -o ConnectTimeout=8 mini 'find ~/.hermes/manager -maxdepth 4 -type f | sort | head -120; ls -l ~/.hermes/SOUL.md ~/.hermes/TOOLS.md ~/.hermes/IDENTITY.md'
   ```
2. Inspect the real repo + production evidence before writing docs:
   - GitHub repo metadata and secrets/workflows names via `gh` on an authenticated host.
   - DNS and HTTP headers via `dig` + `curl -sSI -L`.
   - Repo deploy files: `nextjs/wrangler.toml`, `nextjs/package.json`, `.github/workflows/*`.
3. Fix the remote checkout if needed, but do not clobber local work:
   ```bash
   ssh mini 'cd ~/Desktop/Projects/<repo> && git status --short --branch && git remote -v'
   ssh mini 'cd ~/Desktop/Projects/<repo> && test -z "$(git status --porcelain)" && git remote set-url origin git@github.com:<owner>/<repo>.git'
   ```
4. Write a full runbook under the remote manager reference directory:
   `~/.hermes/manager/reference/<project>-hosting.md`
5. Write a shorter operational workflow/prompt under:
   `~/.hermes/manager/workflows/<project>-manager.md`
6. Add a concise pointer to:
   - `~/.hermes/manager/tools/TOOLS.md`
   - `~/.hermes/manager/README.md`
   - remote durable memory if available (`~/.hermes/memories/MEMORY.md` on this setup)
7. Verify by reading back the runbook, TOOLS pointer, README pointer, memory pointer, and remote repo status.

## maxpetrusenko.com facts captured

- Repo: `appDevelopment-tech/maxpetrusenko.com`
- Mini checkout: `/Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com`
- Active app: `nextjs/`
- Production hosting: Cloudflare Pages project `maxpetrusenko-nextjs`
- DNS/proxy/SSL: Cloudflare zone for `maxpetrusenko.com`
- Apex redirects to `https://www.maxpetrusenko.com/`
- Deploy build: `@cloudflare/next-on-pages` via `npm run pages:build`
- Local deploy: `cd nextjs && npm run deploy` only after explicit deploy approval
- Fallback deploy: GitHub Actions workflow `Cloudflare Pages Fallback Deploy`, manual `workflow_dispatch`, using repo secrets `CLOUDFLARE_ACCOUNT_ID` and `CLOUDFLARE_API_TOKEN`
- Pitfall: stale `.vercel/` artifacts and a root `vercel-build` script exist, but do not mean Vercel is production.
- Pitfall: Contabo/Coolify docs in the repo describe API/future app infrastructure, not root/www hosting unless fresh DNS checks prove otherwise.

## Quality bar

The remote manager should be able to answer Max’s next question without re-discovery: where it is hosted, how deployment works, which commands are safe to run, and what not to confuse with production.
