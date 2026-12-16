# Legacy wired alarm panel integration notes

Use when Max sends photos of an old alarm/security cabinet and wants Hermes/agents to monitor doors, motion, sliders, or alarm state locally without a monitoring subscription.

## Triage pattern

1. Identify the actual control board from inside-cabinet labels, not the installer sticker on the outside.
   - Installer stickers usually identify the monitoring/alarm company, not the panel model.
   - Useful labels: board barcode, PROM/chip label, inside-door wiring diagram, `SUMMARY OF CONNECTIONS`, UL label, handwritten zone notes.
2. Check for a current smart/network bridge before assuming remote access:
   - Look for Ethernet/cellular/IP modules in the cabinet.
   - Probe LAN for common ports: Envisalink/TPI `4025`, Home Assistant `8123`, web `80/443/8080`, ESPHome/Konnected-like devices.
   - Absence of a bridge means Hermes cannot connect directly yet; it does not mean the hardwired sensors are useless.
3. Separate three things:
   - **Old alarm brain**: may be obsolete or unsupported.
   - **Monitoring subscription**: only needed for professional central station dispatch.
   - **Wired sensors**: often the most valuable part; can be reused locally with Home Assistant/Konnected/ESPHome.
4. Before removal, preserve evidence:
   - Photograph every terminal close-up.
   - Photograph inside-door wiring diagram and handwritten zone list.
   - Label each wire pair by zone before moving anything.
5. Safe power-down sequence:
   - Locate/unplug low-voltage AC transformer or breaker first.
   - Disconnect sealed lead-acid backup battery second.
   - Treat siren, smoke/CO, phone-line, and keypad wiring as separate circuits until identified.
6. Recommend modern local monitoring when the user wants agent-visible state:
   - Home Assistant as the event bus.
   - Konnected Alarm Panel Pro conversion/interface kit, or ESPHome wired-zone board.
   - Hermes watches HA events and sends Telegram/Matrix alerts.

## Ademco / Honeywell Vista-specific lessons

- Vista-family panels are common in North America under Ademco, Honeywell, ADT/Safewatch branding.
- Newer/common DIY integrations often target Vista `10P/15P/20P/21IP` rather than every older Vista variant.
- Do not assume Envisalink support for a panel just because it says Vista; verify the exact model against the vendor compatibility list.
- Konnected can often reuse the wired zones even if the original panel is too old to be worth reviving, but exact parallel-interface features vary by model.
- Zone 1 on many Vista panels may be special/isolated for 2-wire smokes; avoid casually moving or tapping it without checking docs.

## Session-specific example: Max's panel, 2026-05-21

Observed from photos:
- Board/model: `ADEMCO / Honeywell / Pittway VISTA-10SE`.
- Board label: `HNY, PCB, VISTA-10SE, W/E2`; `New E2 Programming K4543`.
- Door diagram: `VISTA-10SE SUMMARY OF CONNECTIONS`.
- Install/service note: `Rob & J.H. Jan. 20. 02`.
- Handwritten zones:
  - `10` Front Door
  - `11` Back Door
  - `12` Slider
  - `13` Back Motion
  - `14` Hall Motion
- Power clue: `A/c - Living Room`, likely transformer/circuit location.
- No visible Ethernet/cellular/IP module.
- LAN probe found no obvious alarm bridge on common ports.

Recommendation from this example:
- Do not subscribe to/revive the VISTA-10SE as the long-term brain unless there is a strong reason.
- Preserve the hardwired sensors and labels.
- Replace/bridge into Home Assistant-compatible local hardware later so Hermes can monitor events.
