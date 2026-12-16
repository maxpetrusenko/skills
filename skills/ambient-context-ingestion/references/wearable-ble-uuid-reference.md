# BLE UUID Reference (absorbed from media/wearable-audio-ingestion)

## Omi / Bee Local UUIDs

```
service:  03d5d5c4-a86c-11ee-9d89-8f2089a49e7e
control:  05e1f93c-d8d0-5ed8-dd88-379e4c1a3e3e
audio:    b189a505-a86c-11ee-a5fb-8f2089a49e7e
codec:    AAC with ADTS framing
```

### Firmware/Lifecycle Commands

```
firmware query:  0xC005 little-endian => 05 c0
mute command:    0xC006 + 00
unmute command:  0xC006 + 01 => 06 c0 01
battery query:   0xC00F little-endian => 0f c0
```

## Legacy + Newer Firmware Variants

### Legacy Short Service (older Bee / Pioneer)
```
0000d5c4-0000-1000-8000-00805f9b34fb
```

### Newer Primary Service (firmware ~2024+)
```
e73e0001-ef1b-4e74-8291-2e4f3164f3b5
```

### Newer Control Service
```
594a34fc-31db-11ea-978f-2e728ce88125
```

### Google Fast Pair
```
0000fcf1-0000-1000-8000-00805f9b34fb
```

## macOS CoreBluetooth UUID Mapping

When scanning from macOS, BLE addresses appear as CoreBluetooth UUIDs — not raw MAC addresses.

Example mappings observed on Max's MacBook (2026-05-19 session):
- iPhone/Bee proximity candidates use manufacturer ID `0x004c` (Apple)
- After laptop pairing, Bee advertised and connected: UUID shown in CoreBluetooth listing

## Observed Firmware Responses (MacBook → Bee, after pairing)

From firmware command `05 c0`: `13 06 00 01`  
From battery command `0f c0`: `5a 01`  
From unmute `06 c0 01`: `01 01`

Audio notifications after unmute returned zero payload packets despite speech/music in environment.
macOS BLE notification limitation: `CBATTErrorDomain Code=15 "Encryption is insufficient"` before pairing; resolved after OS-level Bee pairing.
