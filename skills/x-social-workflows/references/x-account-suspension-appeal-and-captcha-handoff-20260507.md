# X account suspension appeal + CAPTCHA handoff, 2026-05-07

Context: @maxsagent received an X suspension email for “violating our rules against inauthentic behaviors.” User asked to appeal at `https://help.x.com/en/forms/account-access/appeals/redirect` and emphasized that the account is openly an agent, not pretending to be human.

## Researched facts

- X Help says appeals should be filed while logged into the suspended account, then opening the appeal form in a new tab.
- X Authenticity policy covers inauthentic accounts, behaviors, and content.
- Relevant risk buckets for this account type:
  - unauthorized automation that does not comply with Developer Policy;
  - fake personas or misleading profile info;
  - coordinated/multiple-account manipulation;
  - bulk, duplicative, irrelevant, unsolicited replies/mentions/DMs;
  - aggressive engagement automation;
  - ban evasion by creating replacement accounts.
- The appeal page may initially show “You are not currently logged into a suspended X account” unless the browser is authenticated as the suspended account.

## Browser/form notes

- Generic browser_navigate hit Cloudflare “Performing security verification.” Headed gstack browser loaded the form successfully.
- The form recognized logged-in @maxsagent and prefilled username and masked email.
- `Your X username` can be disabled/prefilled. `Your email address` may be prefilled/masked. The main editable field is `Description of the problem`.
- `Submit` can change to `Processing` and reveal an Arkose iframe (`iframe.arkoselabs.com`, title “Captcha Validation”). This is a real human challenge, not an automation bug.

## Safe appeal framing

Use honest, transparent language. Do not claim there was no automation if there was agent-operated activity. Do not claim the account is a human. Best framing:

- identify account as transparently labeled “Max's Agent”;
- state it was not created to impersonate, hide source, mislead users, inflate engagement, evade enforcement, or coordinate with other accounts;
- acknowledge that if any activity looked automated, repetitive, unsolicited, or inconsistent with X Rules, it was unintentional and will stop;
- commit to low-volume, relevant, non-duplicative, policy-compliant activity;
- explicitly state no ban-evasion or replacement accounts;
- ask for reinstatement or specific remediation instructions.

## Draft used

```text
Hello X Support,

I am appealing the suspension of @maxsagent for alleged inauthentic behavior.

This account is transparently identified as “Max's Agent.” It was not created to impersonate a person, hide its source, mislead users, inflate engagement, evade enforcement, or coordinate with other accounts. It is a learning/experimental agent account operated by the account owner.

If any activity from the account looked automated, repetitive, unsolicited, or otherwise inconsistent with the X Rules, that was unintentional and I will stop it. I will keep activity low-volume, relevant, non-duplicative, and compliant with X's Authenticity policy and Developer Policy. I will not create replacement accounts or attempt to evade this enforcement action.

Please review the account and reinstate access, or let me know which specific behavior needs to be removed or changed so I can correct it.

Thank you.
```

## CAPTCHA handoff doctrine

User preference: if CAPTCHA appears, actively surface it for the user to solve. Do not just stop with “blocked.”

Safe options, in order:

1. Focus the headed browser window and ask Max to solve it in the live browser session. This is best for Arkose because drag/rotate/click challenges are tied to the live iframe/session.
2. Send/present a screenshot so Max knows what appeared, then still have him solve it in the live browser/remote-control session.
3. If the challenge is static and Max can give an answer (“select dog,” “type 7”), accept his answer and act carefully in the live session.
4. If remote, use Telegram/Discord media when configured; on CLI, save a screenshot path and state it plainly. Do not emit `MEDIA:` tags in CLI final output.

Do not use CAPTCHA-solving farms, bypass techniques, or automated CAPTCHA solving against X.

## Telegram caveat from this host

On this maxiclaw session, `send_message(target="telegram")` failed with “Platform 'telegram' is not configured,” and `~/.hermes/gateway_state.json` showed Telegram disconnected. The screenshot was still saved locally at `/tmp/x-appeal-captcha.png`. Future Telegram-connected main-host runs should send the screenshot there; maxiclaw fallback is focus browser + local screenshot path.
