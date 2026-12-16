# Home Assistant accepted command but light state unavailable

Use this when a dashboard or cron fallback reports a failed light action even though Home Assistant accepted the service call.

## Symptom

A local dashboard endpoint such as:

```bash
POST http://127.0.0.1:3037/api/house-lights/<alias>/action {"action":"off"}
```

returns HTTP 500 with a body like:

```json
{"ok":false,"message":"light.<entity>: Home Assistant accepted off, but state is still unavailable."}
```

In the June 2026 sweep this affected `tapo-l535-227` and `tapo-l535-229`: HA accepted `light.turn_off`, but entity readback stayed `unavailable`, so the cron job remained failed.

## Interpretation

Do not collapse this into either “the light is off” or “the command did not run.” It is a split-layer result:

- Action proof: the service call was accepted by Home Assistant.
- Verification proof: missing, because entity state is unavailable.
- Physical proof: absent unless a trusted state source or human visual confirmation exists.

## Bounded self-heal behavior

For unattended cron/self-heal sweeps:

1. Check the cron/job state and current dashboard process first.
2. Probe the failing endpoint once with a short timeout.
3. If HA again accepts but state is unavailable, report `accepted but verification unavailable`.
4. Do **not** edit schedules, disable verification, or mark success unless Max has explicitly accepted service-call acceptance as sufficient for that specific fallback.
5. Do not repeatedly toggle lights in a loop; one retry/probe is enough.

## Potential fixes

- Fix the Home Assistant/Tapo entity availability so readback works.
- If Tapo/Matter bulbs remain `unavailable` after restarting Home Assistant and the Matter server, check physical/network reachability before more service calls:
  - `ping` known bulb IPs (`192.168.1.227`–`.230`) and inspect ARP for the saved MACs.
  - `uvx --from python-kasa kasa --target 192.168.1.255 discover list` should see powered/reachable Tapo bulbs; an empty list plus incomplete ARP usually means bulbs are powered off, Wi-Fi-isolated, or no longer on the expected IPs.
  - `dns-sd -B _matter._tcp local.` can show whether any Matter operational services are advertising; absence of the expected bulb nodes reinforces offline/unreachable, not “command succeeded.”
- If the fallback is strictly an off-only safety net and Max accepts it, downgrade this dashboard/server condition from hard failure to warning for `off` only, while preserving clear reporting that physical verification is unavailable.
