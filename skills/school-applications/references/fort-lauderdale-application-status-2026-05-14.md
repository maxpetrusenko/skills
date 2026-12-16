# Fort Lauderdale application status audit — 2026-05-14

Use as a worked example for future "did we apply?" checks involving Theo's Fort Lauderdale Pre-K/VPK/Montessori options.

## Status findings

- **International Montessori School of Fort Lauderdale (IMS): inquiry sent, not full application.** Mini session/file/mail searches found research and suggested inquiry text only before 2026-05-14, not a completed application/enrollment confirmation. IMS' site has an `IMS Enrollment` page, but extraction showed it is mostly informational; the actionable path is contact/inquiry or direct email to request/submit the application/admission letter/enrollment form. After Max authorized “inquire 1”, send from the agent Gmail account and verify Gmail shows `Message sent`.
- **Virginia Shuman Young (VSY) Pre-K Microsoft Form: submitted after explicit authorization.** The form can be opened with the school-hosted Microsoft Forms link and filled with known factual values; treat final `Submit` as the lottery/application approval gate. After Max authorized “send vsy”, submit and verify the confirmation text: `Thank you for submitting a PreK application. Notifications will be made in January.`
- **BCPS VPK/Bayview: submitted and waitlisted.** Portal evidence showed Bayview Elementary, Full Day, app created/submitted 05/13/2026, status `Wait Listed`. This does not count as VSY.
- **VSY Focus K-5 magnet: do not submit for Theo's 2026-27 lane.** Earlier browser state showed a Focus magnet app prepared but explicitly not submitted because the child is Pre-K4 age, not KG age, and the projected-grade/field mismatch was risky.

## Tooling lessons

- When browser clicks on Microsoft Forms radio buttons do not visibly stick in the accessibility snapshot, inspect DOM radio state with console:

```js
[...document.querySelectorAll('input[type=radio]')]
  .map((r,i)=>({i, name:r.name, value:r.value, checked:r.checked, text:r.closest('label')?.innerText}))
```

- If needed, click via DOM and dispatch `change`, then re-read DOM state:

```js
const rs = [...document.querySelectorAll('input[type=radio]')];
for (const i of [3,5]) {
  rs[i].click();
  rs[i].dispatchEvent(new Event('change', {bubbles:true}));
}
```

- Do not trust a title like `Enrollment Online Form` as proof there is a submittable application. Extract the page and inspect actual fields/actions. IMS' page showed no application packet fields; its contact page had inquiry fields.
- For private schools, search mail/files for confirmation before saying applied. Distinguish `inquiry/request packet/tour` from `application/enrollment submitted`.
- For authorized private-school inquiries from the agent account, Gmail compose URLs can prefill recipient/subject/body in the headed browser. After clicking Send, verify the UI toast/text says `Message sent`; the draft remaining in the DOM is not failure if the toast appears.
- For final Microsoft Forms submission, verify the post-submit confirmation text, not just a disabled Submit button or lack of validation errors.

## Safe handoff phrasing

- IMS: `inquiry sent from agent Gmail; not a full application until IMS provides/accepts the application packet`.
- VSY Pre-K: `submitted; Microsoft Forms confirmed notifications will be made in January`.
- BCPS Bayview: `submitted/waitlisted; changing preference requires the BCPS VPK email path`.
