# Matrix login when registration is disabled

Context: private Synapse homeserver for Hermes notifications on Contabo, with Element clients on iPhone/Mac.

Reusable lesson:
- A private Synapse homeserver should usually keep public registration disabled.
- If Element shows “Registration has been disabled on this homeserver”, the user is in the create/register flow, not the sign-in flow.
- The correct move is not to enable registration. Use the pre-created user account.

Operator flow:
1. Tell the user to choose Sign in / Log in, not Create account.
2. Use the custom homeserver URL, e.g. `https://matrix.example.com`.
3. Try short username first, e.g. `max`; if the client is picky, use full Matrix ID, e.g. `@max:matrix.example.com`.
4. Retrieve the human account password from the local secret file, not chat/docs. Example shape: `MATRIX_MAX_PASSWORD` in `~/.hermes/secrets/matrix-hermes.env`.
5. If needed, verify login with the Matrix client API using `m.login.password`; only report `login_test=OK`, user ID, and token/device presence. Never print the password or access token.
6. After login, have the user accept the invite to the notification room.

Secret-safe local copy helper:

```bash
awk -F= '/^MATRIX_MAX_PASSWORD=/{print $2}' ~/.hermes/secrets/matrix-hermes.env | pbcopy
```

Secret-safe login smoke test pattern:

```bash
python3 - <<'PY'
import json, subprocess, pathlib
vals={}
for line in pathlib.Path.home().joinpath('.hermes/secrets/matrix-hermes.env').read_text().splitlines():
    if '=' in line and not line.lstrip().startswith('#'):
        k,v=line.split('=',1); vals[k]=v
payload={
  "type":"m.login.password",
  "identifier":{"type":"m.id.user","user":vals['MATRIX_MAX_USER_ID']},
  "password":vals['MATRIX_MAX_PASSWORD'],
}
proc=subprocess.run([
  'curl','-fsS','-X','POST',vals['MATRIX_HOMESERVER'].rstrip('/')+'/_matrix/client/v3/login',
  '-H','Content-Type: application/json','--data-binary','@-'
], input=json.dumps(payload), text=True, capture_output=True)
if proc.returncode:
    print('login_test=FAILED')
else:
    data=json.loads(proc.stdout)
    print('login_test=OK')
    print('user_id='+data.get('user_id',''))
    print('device_id_present='+str(bool(data.get('device_id'))))
    print('access_token_present='+str(bool(data.get('access_token'))))
PY
```
