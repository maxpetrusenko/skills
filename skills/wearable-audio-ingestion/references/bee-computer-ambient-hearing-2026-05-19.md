# Bee Computer ambient hearing lane — 2026-05-19

Purpose: session-specific reference for Bee Computer/Bee Pioneer as a low-latency Hermes hearing source with Contabo DB + Matrix response.

## User goal

Max wants to say “hello world” to Bee and have Hermes reply “i hear you” in Matrix after the utterance is stored/read from Contabo. Desired direction is sub-3s ambient hearing; Bee is preferred for battery/form factor, Apple Watch is not preferred due battery drain.

## Proven cloud fallback

Working path:

```text
Bee connected to iPhone -> Bee Cloud transcript -> bee stream --json --types new-utterance on Mac -> persistent SSH ingest -> /opt/bee-hear/bee_hear.db on Contabo -> Matrix notice/helper
```

Useful checks:

```bash
ps -axo pid,etime,command | grep -E 'bee_hear_watch_fast|bee stream --json|bee_wake_local_router|bee_db_tail' | grep -v grep
ssh contabo 'sqlite3 /opt/bee-hear/bee_hear.db "select id,event_type,substr(replace(text,char(10),\" \"),1,160),received_at from bee_events order by id desc limit 12;"'
```

Observation: after Bee was connected back to iPhone, new Bee Cloud rows arrived in Contabo DB. So the cloud lane is functional when iPhone/app owns the device.

## Matrix hello-world smoke watcher pattern

When testing end-to-end Matrix reply, avoid shell-quoting fragile SQL like `coalesce(text,'')` inside nested SSH heredocs. Use simple SQL and normalize `None` in Python.

Known-good shape:

```bash
ssh contabo 'python3 - <<'"'"'PY'"'"'
import sqlite3, time, subprocess, re, sys
DB="/opt/bee-hear/bee_hear.db"
con=sqlite3.connect(DB)
start=con.execute("select coalesce(max(id),0) from bee_events").fetchone()[0]
pat=re.compile(r"\bhello\b.*\bworld\b|\bworld\b.*\bhello\b|\byellow\b.*\bworld\b|хэло|ворл", re.I)
deadline=time.time()+900
while time.time()<deadline:
    rows=con.execute("select id, text, received_at from bee_events where id>? order by id", (start,)).fetchall()
    for rid,text,received_at in rows:
        start=max(start,rid)
        text=text or ""
        if pat.search(text):
            p=subprocess.run(["python3","/opt/bee-hear/matrix_notice.py","i hear you"], text=True, capture_output=True, timeout=12)
            print(f"matrix exit={p.returncode} stdout={p.stdout.strip()} stderr={p.stderr.strip()}", flush=True)
            sys.exit(0 if p.returncode==0 else p.returncode)
    time.sleep(0.5)
sys.exit(124)
PY'
```

## Direct BLE macOS test result

The direct BLE script already uses the correct sequence:

1. connect to Bee
2. start control notify
3. start audio notify
4. optionally start SMP/extra notify
5. send firmware/battery
6. send unmute/start `06 c0 01`
7. capture

File: `~/.hermes/scripts/bee_raw_stream.py`.

Retests with Bee app audio/music enabled still returned:

```text
raw_packets=0
extra_packets=0
output .aac = 0 bytes
```

So “listen first, then unmute” was not missing; it was already done. Current evidence says macOS/CoreBluetooth can command Bee but does not receive audio producer notifications.

## Omi docs relevance

Omi’s `Integrate 3P Wearables` docs are relevant as an integration methodology, not an automatic Bee bridge. The path is:

1. capture official app BLE traffic, preferably with Android HCI snoop
2. decode service/characteristic/payload format
3. add a device connection class to the Omi app
4. test live transcription

This is useful after proving Bee audio packets on Android/Linux or after capturing official Bee app traffic. It does not remove the need to solve Bee’s BLE audio notification path.

## Practical next lanes

1. Keep Bee cloud fallback for continuity/context.
2. For low-latency raw audio, use Android or Linux gateway, not macOS:
   - request MTU 517
   - subscribe control + audio
   - send `0a c0` get-state
   - send `06 c0 01` unmute/start
   - verify nonzero audio notifications
3. If using iPhone only, use Bee cloud stream as fallback and measure latency; do not call it sub-3s unless proven.
