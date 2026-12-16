# WAS / YC Work at a Startup Automation (2026-08-07)

## Session Outcome

Read-only operations work via JXA. Write operations (Apply clicks) redirect to
`account.ycombinator.com/authenticate` — session auth is isolated from the
osascript-driven tab.

## Key URL Patterns

| Purpose | URL |
|---------|-----|
| Job board | `https://www.workatastartup.com/jobs` |
| Company profile | `https://www.workatastartup.com/companies/<slug>` |
| Job apply page | `https://www.workatastartup.com/jobs/<numeric-id>` (no predictable slug) |
| Application experience tab | `https://www.workatastartup.com/application/experience` |
| Application role tab | `https://www.workatastartup.com/application/role` |
| Application career tab | `https://www.workatastartup.com/application/career` |
| Locke conversation | `https://www.workatastartup.com/conversations/locke` |

## Profile State Probe (JXA)

```javascript
// All filled inputs — get current profile state
(() => {
    const inputs = document.querySelectorAll('input, textarea, select');
    let data = [];
    inputs.forEach(function(i) {
        if (i.value && i.value.trim()) {
            data.push((i.name || i.id) + '=' + i.value.slice(0, 80));
        }
    });
    return JSON.stringify(data);
})()

// Radio/checkbox state
(() => {
    const cbs = document.querySelectorAll('input[type=checkbox]');
    let out = [];
    cbs.forEach(function(c) {
        out.push({name: c.name, value: c.value, checked: c.checked});
    });
    const rads = document.querySelectorAll('input[type=radio]');
    let rdata = [];
    rads.forEach(function(r) { if (r.checked) rdata.push(r.name+'='+r.value); });
    return JSON.stringify({checkboxes: out, radios: rdata});
})()

// React Select (Downshift) inputs
document.querySelectorAll('input[aria-autocomplete]').forEach(function(el) {
    el.value; // current displayed text
});
```

## Known Form Field Names

| Field | Selector | Type |
|-------|----------|------|
| Work summaries | `textarea[name=summary]` | textarea |
| Currently working here | `input[name=is_current]` | checkbox |
| Role (Engineering/etc) | `input[name=role][type=radio]` | radio |
| Job type | `input[name=job_type][type=checkbox]` | checkbox |
| Experience years | `input[name=experience][type=number]` | number |
| GitHub URL | `input[name=github][type=text]` | text |
| Eng type (backend/etc) | `input[name=eng_type][value=be/fs/ml/robotics]` | hidden checkbox — set `.checked=true` |

## Hidden Checkbox Fix (Role Tab)

```javascript
// Enable backend, fullstack, ML engineering types
['be', 'fs', 'ml'].forEach(function(val) {
    var cb = document.querySelector('input[name=eng_type][value=' + val + ']');
    if (cb) cb.checked = true;
});
```

## Apply Button Click (Works for Reading — Auth Blocks Submit)

```javascript
// Click Apply on a job page
(() => {
    const buttons = Array.from(document.querySelectorAll('button, a'));
    let clicked = false;
    buttons.forEach(function(b) {
        if (b.innerText.trim() === 'Apply') { b.click(); clicked = true; }
    });
    return clicked ? 'clicked' : 'not found';
})()
```

## Open State

- WAS session: LOGGED IN (profile data confirmed, 4 work entries visible)
- Apply click: BLOCKED by auth redirect
- Role tab: `eng_type` hidden checkboxes (be, fs, ml) were UNCHECKED — needs fixing before applying to backend/ML roles
