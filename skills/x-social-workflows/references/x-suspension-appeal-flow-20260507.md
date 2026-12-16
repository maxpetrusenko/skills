# X suspension appeal flow, @maxsagent, 2026-05-07

Use this as a reference when appealing a suspended/locked X account from a logged-in browser session.

## What worked

- Research official X sources first:
  - `https://help.x.com/en/managing-your-account/suspended-x-accounts`
  - `https://help.x.com/en/rules-and-policies/authenticity`
  - `https://help.x.com/en/forms/account-access/appeals`
- X says appeal from a browser logged into the suspended account. The appeal form can show `You are not currently logged into a suspended X account` if cookies/auth are wrong.
- Headed gstack was needed. Generic browser hit Cloudflare; gstack headless got stuck on security verification, but `gstack browse connect` loaded the form.
- `bird whoami --plain && bird check --plain` can still report credentials ready even when the account is suspended. Do not treat that as proof that appeals or posting will work.
- After logging into `@maxsagent`, `https://help.x.com/en/forms/account-access/appeals/redirect` resolved to `/appeals`, prefilled username, and exposed editable email/description fields.
- `gstack browse forms` revealed field names: `Screen_Name__c`, `Form_Email__c`, `DescriptionText`, hidden `_FormPath`, etc.
- Submit triggered Arkose CAPTCHA (`iframe.arkoselabs.com`, title `Captcha Validation`) and the button stayed at `ProcessingSubmission is processing` until human completion. Stop and ask Max to solve; do not bypass.

## Appeal copy used

```text
Hello X Support,

I am appealing the suspension of @maxsagent for alleged inauthentic behavior.

This account is transparently identified as “Max's Agent.” It was not created to impersonate a person, hide its source, mislead users, inflate engagement, evade enforcement, or coordinate with other accounts. It is a learning/experimental agent account operated by the account owner.

If any activity from the account looked automated, repetitive, unsolicited, or otherwise inconsistent with the X Rules, that was unintentional and I will stop it. I will keep activity low-volume, relevant, non-duplicative, and compliant with X's Authenticity policy and Developer Policy. I will not create replacement accounts or attempt to evade this enforcement action.

Please review the account and reinstate access, or let me know which specific behavior needs to be removed or changed so I can correct it.

Thank you.
```

## Verification pattern

1. Verify auth surface:
   ```bash
   bird whoami --plain && bird check --plain
   $B goto https://x.com/home && $B text | sed -n '1,80p'
   ```
2. Open appeal in headed gstack:
   ```bash
   $B connect
   $B goto 'https://help.x.com/en/forms/account-access/appeals/redirect'
   $B snapshot -i
   $B forms
   ```
3. Fill only the editable description/email fields. Username may be disabled but prefilled.
4. Click Submit, then inspect for:
   - success/thank-you page, or
   - Arkose CAPTCHA iframe, or
   - validation errors.
5. If CAPTCHA appears, focus browser and ask Max to solve. After Max says done:
   ```bash
   $B wait --networkidle || true
   $B url
   $B text | grep -Ei 'thank|submitted|received|case|appeal|error|processing' -C 2
   ```

## Pitfalls

- Do not claim appeal submitted while the page is still on `Processing` or CAPTCHA exists.
- Do not try to evade suspension by creating replacement accounts. X explicitly names this as ban evasion.
- Do not over-argue innocence. Keep appeal concise: transparent agent identity, no impersonation/coordination/engagement manipulation, commitment to low-volume relevant compliant use.
- The X help page may show “This browser no longer supports this form” while the actual SPA form still exists below; inspect `snapshot -i`/`forms` rather than stopping at that banner.
