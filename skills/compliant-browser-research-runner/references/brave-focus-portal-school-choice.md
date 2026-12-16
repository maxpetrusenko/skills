# Brave + Focus portal school-choice check (Broward)

Session pattern worth reusing when a user asks to use their logged-in Brave browser to verify school-choice/application availability.

## What worked

- Public BCPS school-choice pages can be inspected with the normal browser tools, but some important dates are embedded as images, not text.
- When Firecrawl/web_extract returns `Payment Required` / insufficient credits, stop using Firecrawl for that run and switch to browser DOM extraction, image OCR, or direct page inspection.
- Brave was already running and scriptable via AppleScript on macOS. Use AppleScript for logged-in state checks instead of trying to relogin or copy cookies.

## AppleScript probe pattern

For official submissions, it is OK to fill fields under the user's direction, but stop before final submit unless the user explicitly confirms. After a successful submit, immediately capture proof (screenshot and/or page text) and save a small next-steps note if the workflow has follow-up administrative tasks.

Open the Focus application list in the user's existing Brave session:

```applescript
tell application "Brave Browser"
    activate
    if (count of windows) = 0 then make new window
    set newTab to make new tab at end of tabs of front window with properties {URL:"https://browardschools.focusschoolsoftware.com/focus/Modules.php?modname=Applicant/ApplicationList.php&force_package=SIS&search_modfunc=list"}
    set active tab index of front window to (count of tabs of front window)
end tell
delay 5
tell application "Brave Browser"
    set theTab to active tab of front window
    set theTitle to title of theTab
    set theURL to URL of theTab
    set pageText to execute theTab javascript "document.body.innerText.slice(0,2500)"
    return theTitle & "\nURL: " & theURL & "\nTEXT:\n" & pageText
end tell
```

Inspect controls/forms without clicking anything:

```applescript
tell application "Brave Browser"
    set theTab to active tab of front window
    set js to "JSON.stringify(Array.from(document.querySelectorAll('select,option,button,a,input')).map((el,i)=>({i,tag:el.tagName,text:(el.innerText||el.value||el.getAttribute('aria-label')||el.placeholder||'').trim().slice(0,120),id:el.id,name:el.name,cls:el.className,type:el.type,href:el.href,selected:el.selected,display:getComputedStyle(el).display})).slice(0,200))"
    return execute theTab javascript js
end tell
```

## Broward findings from this run

Public BCPS School Choice showed the 2026/27 late application window open:

- Cycle 1: April 1 – May 15, 2026, closes 8:00 PM
- Status notifications: May 26 – May 31, 2026
- Registration deadline: June 5, 2026
- Cycle 2: June 8 – July 16, 2026, closes 8:00 PM
- Status notifications: August 3 – August 7, 2026
- Registration deadline: August 21, 2026

The user's Focus portal, while logged in, showed:

```text
Applications & Forms
Maksym Petrusenko
2025-2026
Forms
No Available/Required

The district and/or school have not requested that any applications or forms be completed or made any available to complete at this time.
```

Interpretation: application window may be open publicly, but Focus account/application availability can still fail because the student is not linked, a student ID is missing, the relevant year is not exposed in the portal, or the district has not published the form to that account. Report this distinction clearly; do not imply an application is available just because the public page says the window is open.

## VSY Pre-K exception discovered later

Virginia Shuman Young had a separate Microsoft Forms link on its school homepage/news for `School Choice PreK3 and PreK4 Application`, not exposed through the user's Focus Applications & Forms page. For Pre-K3/Pre-K4, the live form did **not** require a BCPS student ID; it asked for:

- student name
- student age as of September 1 of the target school year
- student birthdate
- parent name/email/phone
- active military yes/no
- siblings currently attending VSY yes/no + optional names
- whether a K-5 sibling application was submitted for the same school year yes/no + optional names

Operational lesson: when Focus says `No Available/Required`, also inspect the target school's own site/news links before concluding the user cannot apply. For VSY Pre-K, the public Microsoft Form could be submitted independently. After submit, the confirmation text was: `Thank you for submitting a PreK application. Notifications will be made in January.` Capture a screenshot of that confirmation and flag any stale/odd notification wording for follow-up with the school.

## Parent Portal add-student flow discovered

When the Focus account shows `No Available/Required`, verify whether any student is linked before telling the user the application is unavailable.

Public Parent Portal registration page:

```text
https://browardschools.focusschoolsoftware.com/focus/auth/
```

Useful links exposed there:

```text
Create Parent Portal Account:
https://browardschools.focusschoolsoftware.com/focus/auth/index.php?action=registration&lang=en&online_app=N&return_to_login_page=0

I have an account and need to add my student(s):
https://browardschools.focusschoolsoftware.com/focus/auth/index.php?action=login&lang=en&online_app=N&return_to_login_page=0&type=

Direct add-child form after login/session:
https://browardschools.focusschoolsoftware.com/focus/auth/index.php?action=add&lang=en&online_app=N&return_to_login_page=0&type=
```

In the live Brave session, the add-student flow redirected to `action=students` and showed:

```text
You do not have any linked students at this time.
I would like to ADD A CHILD who is already enrolled.
I am FINISHED adding students. Please take me to the Portal.
```

The add-child form fields were:

```text
values[FIRST_NAME]
values[MIDDLE_NAME]
values[LAST_NAME]
values[STUDENT_ID]
values[BIRTH_MONTH]
values[BIRTH_DAY]
values[BIRTH_YEAR]
submit: Add Student
```

Student ID facts from BCPS quick guides:
- Student ID begins with `06`.
- New-to-BCPS children need a BCPS student number before applying for School Choice.
- To get one, visit any BCPS district school with parent/guardian government-issued photo ID and the child's birth certificate.
- To create/link the parent portal, the parent's email/name must match what is on file with the school; BCPS staff cannot use a `@browardschools.com` email.

BCPS English quick guide PDFs worth reusing:

```text
New student / no BCPS ID:
https://www.browardschools.com/fs/resource-manager/view/8e72e892-adc3-408a-aad0-e6bd9fe169d9

Returning/inactive student with ID:
https://www.browardschools.com/fs/resource-manager/view/4c5ae8c2-8d63-42ca-99de-8e16e635afd9

Current BCPS student:
https://www.browardschools.com/fs/resource-manager/view/c11efa5c-c059-4dd7-ab79-cc081d945558

Mobile app guide:
https://www.browardschools.com/fs/resource-manager/view/61064bb5-8b36-47df-9b28-cfbe5ce3668f
```

Application workflow after successful link:
1. Log into Focus Parent Portal.
2. In the parent navigation panel, click the arrow beside the student's name.
3. Click the appropriate application: Magnet Program, Student Reassignment, or Nova Schools.
4. If Current Grade / Projected Grade are blank, select Current Grade and Save.
5. Complete the application, upload required docs, and only submit after explicit user confirmation; this is an official school application.

Operational pitfall: the user may ask the agent to “apply for me.” It is fine to drive the browser and fill/review, but stop before final submission and ask explicit confirmation. Do not invent or infer child legal details, DOB, grade, or student ID.

## BCPS Student ID vs VSY Pre-K application split

Do not assume all Virginia Shuman Young applications require a BCPS Student ID.

From the 2026/27 live run:

- Focus School Choice / K-5 style applications require the child to be linked to the Focus Parent Portal first.
- Linking requires the student's BCPS Student ID, which begins with `06`, plus birthdate and exact student name.
- If the child is new to BCPS and has never had an ID, BCPS's own quick guide says the parent must visit any District school to request a student number and bring:
  - government-issued photo ID for the parent/guardian
  - the child's birth certificate
- The Focus Parent Portal registration page says the parent email/name must match what the school has on file.
- The Parent Portal "add student" URL observed was:
  `https://browardschools.focusschoolsoftware.com/focus/auth/index.php?action=add&lang=en&online_app=N&return_to_login_page=0&type=`
- The add-child form fields observed were:
  - `values[FIRST_NAME]`
  - `values[MIDDLE_NAME]`
  - `values[LAST_NAME]`
  - `values[STUDENT_ID]`
  - `values[BIRTH_MONTH]`
  - `values[BIRTH_DAY]`
  - `values[BIRTH_YEAR]`

However, VSY also had a separate public Microsoft Forms application for its Pre-K lottery that did not require a BCPS Student ID. The VSY homepage exposed it as "School Choice PreK3 and PreK4 Application" with this URL:

`https://forms.cloud.microsoft/pages/responsepage.aspx?id=y7Ws7nBTWEOpaqN4PJXUIqYCZi-_cklDtm7xc2y7hw9UM0FWMThESDdIQjlIS0pWUUJUVTRNQ1A2RS4u&route=shorturl`

Observed Microsoft Form title:

`Pre-K Program Application to Virginia Shuman Young Montessori`

Observed questions:

1. Student's Name
2. Student's age as of September 1, 2026?
3. Student's Birthdate
4. Parent's Name
5. Parent's E-mail Address
6. Parent's Phone Number
7. Are you active military? Yes/No
8. Does your child have any siblings currently attending VSY? Yes/No
9. Name(s) of sibling currently attending VSY?
10. Did you apply to VSY for a K-5 sibling for the 2026-27 school year? Yes/No
11. Name(s) of siblings applied to VSY?

Operational pitfall: when the user says they do not have a BCPS ID, do not keep repeating the Focus-only path. First determine whether they are applying for Pre-K3/Pre-K4 or K-5. If Pre-K, open the VSY Pre-K Microsoft Form and proceed without a BCPS ID. If K-5, explain the physical ID-request step and stop trying to complete the Focus application until the ID exists.

## OCR/image dates

Important dates were on Finalsite-hosted PNGs. Browser DOM contained alt text and image URLs. If vision is vague, download and OCR locally:

```bash
python3 - <<'PY'
import urllib.request, pathlib
url='https://resources.finalsite.net/images/f_auto,q_auto/v1777298427/browardschoolscom/hiya0xzo6hkm3bll02l2/Choice-ImportantDates2627.png'
p=pathlib.Path('Choice-ImportantDates2627.png')
urllib.request.urlretrieve(url,p)
print(p, p.stat().st_size)
PY
tesseract Choice-ImportantDates2627.png stdout --psm 6
```

Quirk: `tesseract /tmp/file.png stdout --psm 6` failed on this Mac with a Leptonica file-open error, while copying the PNG into the working directory and running `tesseract ./file.png stdout --psm 6` worked.
