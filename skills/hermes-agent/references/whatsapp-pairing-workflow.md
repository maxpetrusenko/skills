# WhatsApp Pairing Workflow for Hermes Agent

## Overview
This document outlines the reliable workflow for pairing Hermes Agent with WhatsApp using the Baileys-based bridge and wacli for verification.

## Prerequisites
- Hermes Agent installed and configured
- WHATSAPP_MODE=bot in .env
- WHATSAPP_ENABLED=true in .env
- WHATSAPP_ALLOWED_USERS set to Max's WhatsApp JID (without @s.whatsapp.net)
- wacli installed on the worker machine (Mac mini/maxiclaw)
- Node.js >= 18 available

## Step-by-Step Workflow

### 1. Environment Preparation
```bash
# Verify .env contains:
WHATSAPP_ENABLED=true
WHATSAPP_MODE=bot
WHATSAPP_ALLOWED_USERS=17865436688  # Max's numeric ID from phone number
```

### 2. Generate Fresh Pairing Code with Unique Label
Use the pairing script to generate a code with a timestamp/unique label to avoid "already linked" conflicts:

```bash
# On worker machine (maxiclaw):
label="HermesMini$(date +%M%S)"
cd ~/.hermes/hermes-agent/scripts/whatsapp-bridge
node ./pair_whatsapp_code_unique.mjs /Users/maxsmacmini/.hermes/whatsapp/session 19542759666 "$label"
```

This outputs:
- PAIRING_LABEL=HermesMiniXXXX
- PAIRING_CODE=XXXXXX

### 3. Enter Code on Agent Phone
On the WhatsApp account for +1 954 275 9666:
1. Go to WhatsApp Settings → Linked Devices
2. Tap "Link a device"
3. Choose "Link with phone number instead"
4. Enter the 8-character code shown above

### 4. Monitor for Pairing Completion
The background script watches for:
- `CONNECTED_AND_CREDS_SAVED` in the pairing log
- Presence of `~/.hermes/whatsapp/session/creds.json`

### 5. Post-Pairing Automation
Once pairing succeeds, the workflow automatically:
1. Creates or finds the "Hermes Test" group with Max
2. Restarts the Hermes gateway to pick up new credentials
3. Sends a test message: `@maxsagent reply exactly: WA_TEST_OK [random_marker]`
4. Waits for Hermes to reply in the group with the exact marker

### 5. Troubleshooting Common Issues

#### "Already Linked" Error
If WhatsApp says "couldn't link device, it's already linked":
1. On the agent phone, go to Linked Devices
2. Look for old Hermes-related sessions (HermesAgent, HermesMini*, Chrome/macOS, etc.)
3. Log out/remove those stale sessions
4. Repeat from step 2 with a fresh pairing code

#### Pairing Code Expires (408 Error)
If the bridge logs show `ON_CLOSED=408`:
1. The pairing-only bridge timed out waiting for code entry
2. Generate a fresh code and enter it more promptly (<2 minutes)

#### Credentials Not Saving
If pairing succeeds but creds.json isn't created:
1. Check bridge logs for filesystem errors
2. Verify `~/.hermes/whatsapp/session` directory is writable
3. Ensure no stale session files are locking the directory

#### Gateway Doesn't Pick Up New Session
If WhatsApp shows connected but Hermes doesn't respond:
1. The gateway may need restarting to load new creds.json
2. The restart script handles this automatically
3. Manually: `hermes gateway restart`

## Verification Steps
After successful pairing, verify with:
```bash
# Check Hermes sees WhatsApp as connected
hermes gateway status

# Send a test DM from Max's phone to the agent number
# Hermes should respond with normal processing indicators
```

## Files Involved
- `~/.hermes/.env` - Configuration
- `~/.hermes/hermes-agent/scripts/whatsapp-bridge/bridge.js` - Baileys bridge
- `~/.hermes/logs/whatsapp-pair-code.log` - Pairing process output
- `~/.hermes/whatsapp/session/creds.json` - Encrypted session credentials
- `~/.hermes/whatsapp/hermes-test-group-jid.txt` - Test group JID
- `~/.hermes/whatsapp/hermes-test-marker.txt` - Random marker for test messages

## Notes
- Always use the unique-label pairing script to avoid device conflicts
- The agent phone must be the dedicated WhatsApp number (+1 954 275 9666), not Max's personal phone
- wacli on the worker machine is used for final verification, not for pairing
- Never expose creds.json or session contents - they are encrypted but sensitive