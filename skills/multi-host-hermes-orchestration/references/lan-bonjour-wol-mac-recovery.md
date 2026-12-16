# LAN Bonjour + Wake-on-LAN recovery for non-Tailscale Macs

Use when a Mac is expected to be local/on but is missing from Tailscale or the remembered hostname/IP is stale.

## Field-tested pattern

1. Do not stop at the old Tailscale peer/IP. Check local Bonjour/mDNS and LAN service discovery.
2. Recover old LAN evidence from past sessions or ARP logs if needed: IP, MAC address, Bonjour service names.
3. Send Wake-on-LAN packets to the last known MAC on the LAN broadcast address, then poll for several minutes.
   - Send to UDP ports 9 and 7 on both `192.168.1.255` and `255.255.255.255`.
   - Bind to the LAN interface IP if routing/VPN state is ambiguous.
4. Poll more than the stale IP:
   - `arp -an`
   - `ping <old-ip>`
   - `nc -vz <old-ip> 22 445 5000 7000`
   - `dns-sd -B _ssh._tcp local.`
   - `dns-sd -B _smb._tcp local.`
   - `dns-sd -B _airplay._tcp local.`
   - `dns-sd -B _companion-link._tcp local.`
5. If Bonjour shows a human/device name, resolve it instead of forcing the old IP:
   - `dns-sd -L '<Instance Name>' _ssh._tcp local.`
   - `dscacheutil -q host -a name <hostname>.local`
   - `dns-sd -G v4 <hostname>.local`
6. Once reachable, distinguish machine reachability from agent access:
   - Ping/Bonjour/open SSH proves the Mac is awake.
   - `Permission denied (publickey,password,keyboard-interactive)` proves SSH is reachable but this host’s key is not authorized for that user.
   - Open ports only 22/445 often means file sharing/remote login are up but no Hermes/dev HTTP service is exposed.
7. If SSH auth fails, ask for the correct username/key or have the user add this host’s public key to the target user’s `~/.ssh/authorized_keys`. Do not claim Hermes is broken until authenticated inspection is possible.

## Example outcome

A remembered peer `macbook-air` / `192.168.1.177` stayed unreachable after WoL. Bonjour revealed `Enina’s MacBook Pro` advertising `_ssh._tcp` and `_smb._tcp`; resolving `Eninas-MacBook-Pro.local` gave `192.168.1.236`. Ping and SSH port were alive, but all tested usernames failed public-key auth, so Hermes inspection was blocked at credential/authorization rather than wake/network/Hermes runtime.

## Pitfalls

- A user may call the device “2015 Mac” or “MacBook Air” while Bonjour advertises a newer/stale/different name. Trust live Bonjour and DNS resolution over memory.
- Do not harden transient old IPs into durable facts. Treat DHCP leases and private Wi-Fi MACs as clues, not truth.
- Do not mislabel SSH auth failure as machine offline or Hermes failure.