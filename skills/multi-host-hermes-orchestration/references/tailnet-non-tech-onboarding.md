# Tailnet Onboarding for Non-Technical Family Hosts

Field-tested recipe for adding a computer Max interacts with regularly — and especially a non-technical family member's Windows PC — into his fleet over a tailnet. The shape of the problem is identical for any relative: SSH-from-MBP to a residential IP, with CGNAT, Windows, and zero admin on the user's side as the usual constraints.

## The first minute: CGNAT diagnostic

A public IP pings from a remote network. A CGNAT IP does not. Test once before suggesting port forwarding:

```bash
ping -c 2 -W 3 <target-ip>        # CGNAT → 100% packet loss
nc -z -w 2 <target-ip> 22         # CGNAT → timeout, not "refused"
```

If both fail and the IP is in a residential range (Rostelecom / MTS / Beeline / mobile carriers all do this in Russia; Comcast / Verizon do it in the US), stop trying to punch ports. Pivot to a NAT-traversing overlay. The Tailscale handshake is the easiest one to explain to a non-tech user.

The 2026-06-08 dad's-PC case: IP `94.143.242.3` (Rostelecom Moscow region by range), ping 100% loss, TCP 22 / 2222 / 80 all timed out, not refused. That is CGNAT, not "SSH isn't running." The fix is the tailnet, not the SSH server.

## Default path: Tailscale (Windows 10/11)

Send the user this, with no translation. Russian works for a Russian-speaking relative; substitute the language for whoever it is.

```
Шаг 1. Включи компьютер и не усыпляй его
Шаг 2. Открой https://tailscale.com/download/windows
Шаг 3. Скачай и установи Tailscale
Шаг 4. После установки откроется окно — войди через Google
        (используй свою gmail, Max скажет какой)
Шаг 5. Появится окошко с надписью "Connected" и твой адрес
        вида 100.x.y.z — СКИНЬ МНЕ ЭТОТ АДРЕС
Шаг 6. Не закрывай Tailscale, пусть висит в трее
```

Once they reply with a `100.x.y.z`, the agent SSHs in directly: `ssh user@100.x.y.z` (or `Administrator@` for the default Windows account). From there, install OpenSSH Server, Bitwarden, or whatever else, no router dance, no port forwarding.

The "use your gmail" Google auth is a feature, not a bug — the user does not need a separate Tailscale account, and Max can later share the tailnet with them by accepting the join from his admin console.

## Fallback path: hand-installed OpenSSH (when Tailscale is blocked)

Use only when the user cannot install Tailscale: work PC with no admin rights, locked-down corporate machine, or a relative who panics at "install software."

PowerShell block, all run as Administrator:

```powershell
# 1. Open Settings → Apps → Optional features → Add a feature → OpenSSH Server → Install
#    (or, scripted:)
Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0

# 2. Start the service and make it persistent
Start-Service sshd
Set-Service -Name sshd -StartupType Automatic

# 3. Open the firewall
New-NetFirewallRule -Name sshd -DisplayName 'OpenSSH Server' `
  -Enabled True -Direction Inbound -Protocol TCP -Action Allow -LocalPort 22

# 4. Verify it listens
Get-NetTCPConnection -LocalPort 22 -State Listen
```

Then have them open https://ifconfig.me in a browser and send the IP. **Still likely to fail behind CGNAT** — but if their ISP is one of the few that gives a public IPv4, this works without any third-party software.

## Control plane: Tailscale hosted vs headscale self-hosted

Tailscale's hosted control plane is free for ≤100 devices and zero-infra. Use it for:

- ≤5 hosts
- one operator (Max)
- no need to namespace or audit
- fastest path to "I can SSH into dad's PC tonight"

Self-host headscale on Contabo when:

- the fleet grows past a handful of hosts
- multiple operators (partner machines, a client, a co-founder)
- namespaces / ACLs / audit trail become necessary
- Cost or vendor-lock-in matters (headscale is MIT-licensed, runs as a single binary)

For the 2026-06-08 ask, **Tailscale hosted is the right first step.** Don't self-host headscale on day one of "add dad's PC" — that is over-engineering the first problem.

When self-hosting headscale on Contabo: use `manager/scripts/coolify-deploy` and `coolify-app-status` rather than hand-installing systemd units. The Coolify path handles Traefik labels, env persistence, and rollback, and the existing fleet runbook already documents it. Skipping it means duplicating infrastructure for no reason.

## "Share with users for onboarding" — the public-facing approval ladder

When Max asks for IPs to share with users, the ask is **public-facing** even if it sounds like an internal step. In the `manager/` gate, this usually lives at tier 2 or 3 and needs explicit `--approval`. The agent should not just "send it."

Concretely: do not paste onboarding IPs (or any IP that maps to a personal or family machine) into a chat reply, an X post, a Telegram message, or an email. The IP itself leaks the rough geolocation and the ISP, and combined with the host's purpose (dad's PC, partner machine) it is a small but real social-engineering foothold. Prefer:

- a private DNS name under a domain Max owns
- Tailscale MagicDNS names (the `100.x.y.z` is internal anyway)
- a Cloudflare-tunneled URL with auth, if a public surface is required

The agent's default is to push back and propose the safer path, then implement under explicit approval.

## Verification once the family member is on the tailnet

From the MBP:

```bash
ssh -o ConnectTimeout=5 <user>@100.x.y.z 'hostname; ipconfig | findstr /i "IPv4"'
```

The Tailscale ping is a separate, easier signal:

```bash
tailscale ping <user>@100.x.y.z
```

If either works, the family member is reachable over the tailnet. From there, install whatever was the original reason for the ask (Bitwarden, OpenSSH, a file share, a backup agent). Document the new host in `manager/catalog/` and add it to the tailnet inventory, but **never** write the residential public IP into a manager doc — write only the Tailscale `100.x` address.

## What the agent should not do

- Suggest port-forwarding the home router to a non-tech user. They will break something, and the ISP will not help.
- SSH to a residential IP on port 22 and assume "the host is down" when the connection times out. That timeout is almost always CGNAT, not the host.
- "Just install Bitwarden" as the first step. First step is **reachability**; the rest follows.
- Print or store residential public IPs in chat history, manager docs, or memory. The 100.x tailnet address is fine; the 94.143.x.x is not.
- Self-approve the "share with users" piece. It is the moment the gate exists for.
