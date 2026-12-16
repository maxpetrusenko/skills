# Provisioning a dedicated off-VPS Docker build host

Recipe for standing up a build-only VPS (the durable fix for pitfall 19: stop building `next` on the
box that serves production). Hosted on Contabo, Ubuntu 24.04, root-only SSH, no brain content, no
HTTP surface.

## Order

1. **Docker Engine from docker.com's apt repo** (not Ubuntu's `docker.io`), plus
   `docker-buildx-plugin`. Verify `docker run --rm hello-world`.
2. **User `max`** (`useradd -m -s /bin/bash -G sudo,users max`), `passwd -l max`, and a NOPASSWD sudo
   drop-in, mirroring the production host exactly.
3. **Read-only deploy key + clone**, one new key per host:
   ```
   ssh-keygen -q -t ed25519 -N '' -C '<host>-ro' -f /home/max/.ssh/tantra_build_key
   ```
   Add the PUBLIC half with `gh api repos/<o>/<r>/keys --method POST -f title='<host> ro'
   -F read_only=true`. Remote form: a `~/.ssh/config` alias
   (`github-tantra-build` -> github.com, user git, IdentitiesOnly) and
   `git@github-tantra-build:<owner>/<repo>.git`.
4. **GHCR credential**: reproduce the SAME identity CI already pushes with, don't mint a new PAT.
   Read the existing host's `/root/.docker/config.json`, resolve the identity *without* printing the
   token (base64-decode, `POST /user` with `Authorization: token` -> login + `x-oauth-scopes`), then
   copy only the `auths.ghcr.io` entry across a pipe (never into your terminal):
   ```
   ssh prod 'python3 -c "...json.dumps({\"auths\":{\"ghcr.io\":c[\"auths\"][\"ghcr.io\"]}})"' \
     | ssh builder 'install -d -m 700 /root/.docker && install -m 600 /dev/stdin /root/.docker/config.json'
   ```
5. **Leave the STARED buildx builder as the plain `docker` driver** (`docker buildx ls` -> the starred
   one must be `default` with driver `docker`), matching the production host, then one real `--push`
   build to prove push rights, then delete the throwaway tag.

   Do NOT make a `docker-container` builder the default. With that driver `--push` sends the image
   straight to the registry and **nothing lands in the local image store**, so the pipeline's own
   "confirm the pushed image is really on the host" step (`docker image inspect <ref>:<sha>`) fails on
   a build that actually succeeded. A `container-builder` may exist alongside it for cache work; it
   must not be the starred default.

## Verification set that actually proves each step

```
docker version --format 'client={{.Client.Version}} server={{.Server.Version}}'
docker run --rm hello-world
runuser -u max -- env HOME=/home/max git -C <dir> log -1 --format='%H %s'
runuser -u max -- env HOME=/home/max git -C <dir> push --dry-run origin HEAD:refs/heads/main   # must be REFUSED
docker buildx ls
docker manifest inspect ghcr.io/<o>/<pkg>:latest        # proves the credential authenticates
sshd -T | grep -i passwordauthentication                # must be 'no' — the only proof that counts
```

A read-only deploy key refuses a dry-run push with *"The key you are authenticating with has been
marked as read only"*; a push that succeeds means the key was created without `read_only=true`.

## Pointing CI at the host (the part that is not a secrets swap)

A build job and a deploy job that both read `CONTABO_SSH_HOST/USER/KEY` cannot be repointed by
changing those three secrets: the deploy job's host pre-pull, its Coolify trigger (`127.0.0.1:8000`)
and its running-container poll are all PRODUCTION operations, so repointing them sends the deploy to a
box with no Coolify. Split the names, then change only the build job's references:

```
ADD   BUILD_HOST_SSH_HOST / BUILD_HOST_SSH_USER / BUILD_HOST_SSH_KEY   (new repo secrets)
KEEP  CONTABO_SSH_* and the Coolify token unchanged
EDIT  the build job only
```

Two mechanical details that decide whether the split works:

- **Decide per STEP which host it belongs to, not per job.** A step is a build-host step if it needs
  Docker or GHCR auth, or if it asks a question about the artifact. In the standard shape that moves
  the ssh-key setup, the memory preflight, the build itself, the "confirm the pushed image is on the
  host" inspect, and the registry-visibility wait poll. A step that inspects the RUNNING container or
  triggers Coolify stays on production. Leaving the artifact checks on the old host still passes while
  proving nothing about the new one.
- **Edit the job boundary programmatically, not by find-and-replace.** The same secret names appear in
  both jobs, so a blind replace rewrites the deploy too. Split the file on the `\n  deploy:\n` marker,
  rewrite only the head, then assert the split: print `BUILD_HOST_SSH_` and `CONTABO_SSH_` counts per
  job and require `0` of the wrong family in each. Re-parse the YAML with a real parser afterwards
  (Ruby's `YAML.load_file` is always present on macOS; a `yaml` npm module often is not) and confirm
  the deploy job kept its load-bearing job name, since an external gate may grade that exact name.

The workflow file itself usually IS in the deploy workflow's own `paths:` list, so merging the CI
change deliberately fires a build+deploy through the new host — that first run is the real end-to-end
proof, not a smoke build.

## Verification battery before you trust the new build path

Run every one of these as the CI user with the key you just uploaded as the secret — not as root with
your own alias — BEFORE merging the wiring:

```
ssh -i <key> -o IdentitiesOnly=yes <ci_user>@<host> 'whoami; true'      # the CI user, not root
ssh ... '<ci_user>@<host>' 'sudo -n true'                               # passwordless sudo for the build wrapper
ssh ... 'cd <clone> && git fetch --quiet origin && git log --oneline -1 origin/main'
ssh ... 'sudo -n docker buildx ls | head -3'                            # which driver is STARRED
ssh ... 'sudo -n test -x /usr/local/bin/build-preflight.sh'
ssh ... 'free -m'                                                       # vs the preflight floors
```

- **Your interactive ssh alias is not the CI identity.** An alias configured with `User root` lands you
  as root on a host where CI logs in as `max`; the repo clone is owned by that user, so `git` under root
  answers `fatal: detected dubious ownership in repository at ...` and a `git fetch` that CI will run
  fine looks broken. Diagnose ownership (`ls -ld`, `stat -c '%U:%G %a'`) and re-test as the CI user
  (`sudo -n -u <ci_user> git -C <clone> fetch --dry-run origin`) before blaming the pipeline.
- **A warm-cache smoke build proves nothing about build capability.** `buildx build --push` on an
  unchanged tree returns rc 0 in seconds with most steps `CACHED` (measured: 5.5 s wall clock, 27 of 33
  steps cached). Read the step list with `--progress plain` and count `CACHED` vs total before calling
  it evidence; a real build is one whose inputs changed, or the same build with the cache invalidated.

## Deleting a throwaway GHCR tag

GHCR versions are deleted whole (`DELETE /user/packages/container/<pkg>/versions/<id>`), so a tag can
only be removed if no OTHER tag shares its version — a manifest pushed under two tags would take both
down. List versions, assert the target tag is alone on its version, delete, then re-list and confirm
the tag is gone AND `:latest` still resolves. Needs `delete:packages`; the host's `docker login`
credential usually already carries it, which is why the delete runs ON the build host.

A local `gh` token frequently lacks `read:packages`/`delete:packages` (`403`, and then a `422
version_id must be an integer` because the jq filter produced nothing). Do the list+delete from the
build host's docker credential instead; if neither credential can do it, report the leftover tag
rather than claiming a clean environment.

## Store the operator credentials in the vault

The host's private deploy key belongs in the secrets store (Doppler) so the box is rebuildable. Pipe
it out and in without it ever reaching a terminal:

```
ssh builder 'cat /home/max/.ssh/tantra_build_key' \
  | doppler secrets set <NAME> --project <p> --config <c> --no-interactive >/dev/null
```

Prove the stored value is the right key by FINGERPRINT, never by printing it:

```
tmp=$(mktemp -t dvk); chmod 600 "$tmp"
doppler secrets get <NAME> -p <p> -c <c> --plain > "$tmp"
ssh-keygen -lf "$tmp"     # compare against the local public key's fingerprint
shred -u "$tmp"
```

`ssh-keygen -lf /dev/stdin` does NOT work for this: `/dev/stdin` reports mode 0660 and the key is
ignored as "too open".
