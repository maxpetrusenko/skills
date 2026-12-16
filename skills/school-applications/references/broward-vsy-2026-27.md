# Broward / Virginia Shuman Young Montessori 2026-27 application notes

Captured from May 13, 2026 session.

## Official pages checked

- VSY magnet program page: https://virginiayoung.browardschools.com/academics/learning-at-our-school/magnet-program
- BCPS School Choice: https://www.browardschools.com/bcps-departments/school-choice123
- BCPS Important Dates: https://www.browardschools.com/bcps-departments/school-choice123/dates
- BCPS Apply for 2026/27: https://www.browardschools.com/fs/pages/118543
- BCPS Focus help: https://www.browardschools.com/bcps-departments/information-systems/focus-student-information-system
- VSY Pre-K form from school home page: Microsoft Forms URL linked from https://virginiayoung.browardschools.com/

## Key findings

- BCPS School Choice late application window was open.
- Cycle 1 deadline shown by BCPS: April 1 to May 15, 2026 at 8 PM.
- Cycle 2 shown by BCPS: June 8 to July 16, 2026 at 8 PM.
- BCPS K-12 magnet / reassignment / Nova applications use the Focus Parent Portal.
- VSY K-5 magnet instructions: log into Focus, open “Magnet & Reassignment”, choose “BCPS Magnet Program Application 2026-27”, select Virginia Shuman Young Montessori.
- Elementary magnet has no academic entrance requirements, but kindergarten requires student to be 5 years old by September 1.
- VSY Pre-K is separate from K-5 magnet and is fee-based. Official VSY page said $100 non-refundable application fee and $725/month tuition. No Pre-K transportation.
- VSY Pre-K form title: “Pre-K Program Application to Virginia Shuman Young Montessori”. It says: “Apply to the VSY PRE-K lottery here… Notifications will be made as seats become available.”
- If the Focus portal shows a projected KG grade for a child who is still 4 on the September 1 cutoff, do not submit K/Nova/Magnet applications from that page without confirmation. Report it as a projected-grade mismatch to resolve with the school/district.
- A submitted VSY Pre-K Microsoft Form confirmation page may only say “Thank you for submitting a PreK application. Notifications will be made in January.” Capture a screenshot for evidence; Microsoft Forms may not expose a reusable confirmation number.
- Florida VPK eligibility/certificate is a separate state/coalition path from VSY’s own Pre-K lottery/application; verify both when Max asks “is Theo applied?”

## Age-cutoff example

For a child born 2021-10-16 and the 2026/27 year:

```python
from datetime import date
birth = date(2021, 10, 16)
cutoff = date(2026, 9, 1)
age = cutoff.year - birth.year - ((cutoff.month, cutoff.day) < (birth.month, birth.day))
# age == 4
```

Result: not eligible for kindergarten in 2026/27 because the child is still 4 on September 1, 2026. Correct VSY path is Pre-K4, not K-5 magnet in Focus.

## Form fields seen after clicking Start now

1. Student's Name
2. Student's age as of September 1, 2026
3. Student's Birthdate
4. Parent's Name
5. Parent's E-mail Address
6. Parent's Phone Number
7. Are you active military? Yes/No
8. Does your child have any siblings currently attending VSY? Yes/No
9. Name(s) of sibling currently attending VSY?
10. Did you apply to VSY for a K-5 sibling for the 2026-27 school year? Yes/No
11. Name(s) of siblings applied to VSY?

## Operational lesson

When Max says he is logged into the portal but cannot see how to apply, first verify whether the child belongs in the portal-based track. In this case the missing K-5 path was likely not a Focus problem; the child was Pre-K4 age and needed the separate VSY Pre-K Microsoft Form.
