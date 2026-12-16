# Contabo Matrix homeserver for Hermes notifications

Use when Max wants Hermes notifications/leads delivered to Element/iPhone across MacBook, Mac mini, and VPS.

Field-tested pattern from 2026-05-15:

## Host split

- Put the always-on Matrix homeserver on Contabo/VPS.
- Keep the Mac mini as the private Hermes/WhatsApp gateway owner and worker.
- Do not run a second public Hermes gateway on the VPS unless explicitly needed; duplicate gateway ownership creates cross-host conflicts.

## Synapse on Contabo behind Coolify Traefik

Install Synapse in a dedicated folder, attach it to the existing `coolify` Docker network, and expose only via Traefik labels:

```yaml
services:
  synapse:
    image: matrixdotorg/synapse:latest
    container_name: hermes-matrix-synapse
    restart: unless-stopped
    volumes:
      - ./synapse:/data
    networks:
      - coolify
    labels:
      - traefik.enable=true
      - traefik.docker.network=coolify
      - traefik.http.routers.hermes-matrix.rule=Host("matrix.example.com")
      - traefik.http.routers.hermes-matrix.entrypoints=https
      - traefik.http.routers.hermes-matrix.tls=true
      - traefik.http.routers.hermes-matrix.tls.certresolver=letsencrypt
      - traefik.http.services.hermes-matrix.loadbalancer.server.port=8008
networks:
  coolify:
    external: true
```

Generate config:

```bash
DOMAIN=matrix.example.com
BASE=/opt/hermes-matrix
mkdir -p "$BASE/synapse"
docker run --rm -v "$BASE/synapse:/data" \
  -e SYNAPSE_SERVER_NAME="$DOMAIN" \
  -e SYNAPSE_REPORT_STATS=no \
  matrixdotorg/synapse:latest generate
```

Set `public_baseurl: https://matrix.example.com/` in `homeserver.yaml`.

## DNS / TLS gotchas

- Prefer a real subdomain under Max's domain, e.g. `matrix.maxpetrusenko.com`, DNS-only A record to the VPS.
- Avoid public wildcard IP domains like `sslip.io` for production-ish setup; Let's Encrypt can rate-limit popular registered domains globally.
- Quote Traefik Host rules exactly as `Host("domain")` or backtick form in labels. Bad shell quoting can produce `Host()` or escaped `Host(\"domain\")`, both invalid.
- Verify from inside the VPS and externally:

```bash
curl -fsS https://matrix.example.com/_matrix/client/versions | head -c 120
ssh contabo 'docker exec coolify-proxy wget -qO- --timeout=5 http://hermes-matrix-synapse:8008/_matrix/client/versions | head -c 120'
```

## Hermes Matrix env keys

Hermes Matrix gateway/send-message config needs:

```env
MATRIX_HOMESERVER=https://matrix.example.com
MATRIX_USER_ID=@hermes:matrix.example.com
MATRIX_ACCESS_TOKEN=...
MATRIX_HOME_ROOM=!roomid:matrix.example.com
MATRIX_HOME_ROOM_NAME=Hermes_Leads
MATRIX_ENCRYPTION=false
MATRIX_REQUIRE_MENTION=false
MATRIX_FREE_RESPONSE_ROOMS=!roomid:matrix.example.com
MATRIX_ALLOWED_ROOMS=!roomid:matrix.example.com
```

Pitfall: bare `.env` files sourced by shell cannot safely contain unquoted spaces. Use `MATRIX_HOME_ROOM_NAME=Hermes_Leads` or quote values if every loader supports quoting.

## Secret handling

- Store account passwords/tokens under `~/.hermes/secrets/`, chmod 600.
- Put only runtime Matrix variables in `~/.hermes/.env`.
- Sync Matrix runtime keys to MacBook/Mac mini/worker hosts; do not blindly sync Telegram/WhatsApp gateway ownership tokens.
- Use direct SSH/scp or approved secret store. Never paste Matrix access tokens or generated passwords into chat/runbooks.

## User/iPhone onboarding

- Install Element on iPhone.
- Homeserver: `https://matrix.example.com`.
- Human account can be a local Matrix user such as `@max:matrix.example.com`.
- Invite the human account to the private Hermes Leads room and have Max accept it in Element.

## Verification send

```bash
set -a; source ~/.hermes/.env; set +a
python3 - <<'PY'
import os,json,urllib.request,time,urllib.parse
hs=os.environ['MATRIX_HOMESERVER'].rstrip('/')
room=os.environ['MATRIX_HOME_ROOM']
token=os.environ['MATRIX_ACCESS_TOKEN']
txn='verify_'+str(int(time.time()*1000))
url=f'{hs}/_matrix/client/v3/rooms/{urllib.parse.quote(room, safe="")}/send/m.room.message/{txn}'
payload=json.dumps({'msgtype':'m.text','body':'Hermes Matrix bridge test'}).encode()
req=urllib.request.Request(url,data=payload,method='PUT',headers={'Authorization':'Bearer '+token,'Content-Type':'application/json'})
print(json.load(urllib.request.urlopen(req, timeout=20)))
PY
```
