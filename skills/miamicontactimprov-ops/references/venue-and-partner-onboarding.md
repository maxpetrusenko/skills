# Venue / partner onboarding pack (Contact Improv)

What a venue, studio, or wellness space asks for when it hosts Max's class, and how to
produce it without inventing copy.

## The four asks

1. A document about the facilitator (bio).
2. A document about the class.
3. Photos, high quality, as many as possible.
4. Video.

Deliver 1 and 2 as `.docx` — they paste them into their own templates, and markdown is not a
deliverable. Upload the files to the folder the venue names FIRST, then send the reply: a
reply that says "adding them this week" with files that land days later drifts apart, and the
folder is what the venue's promo team actually works from.

## Document shapes

Bio:

- Short version, ~40-50 words, third person — for promo captions and line-ups.
- Full version, ~200 words, first person, in his voice: how the practice reached him, what he
  teaches (weight sharing through the skeleton, one rolling point of contact, falling and
  rolling out, declining and pausing taught as technique), who walks in (no dance background),
  his other movement work, and how a session feels start to end.
- A short stage intro for a host reading him in.
- Contact block: Instagram handles, site, email.

Class description:

- Short version, ~50 words.
- The hour-by-hour shape of the two hours: solo warm-up, then material worked with different
  partners, then the open dance / jam.
- Who it is for, what to wear and bring (long sleeves and pants, nothing with zippers or
  jewellery, bare feet or socks, water, knee pads), the safety and consent framing (falling
  taught first, either person can stop a dance at any time, injuries flagged before class),
  the practical block (day, time, price, registration deadline, level, facilitator contact),
  and three one-line blurbs they can lift straight into promo.

Source the copy from the site before writing anything new (`site/about.html`,
`site/fundamentals/index.html`). Keep the vocabulary of the practice intact — weight sharing,
rolling point of contact, open dance, jam — because it is what makes the class findable by
people already looking for it.

## Photo and video reality check

Run this before promising assets:

```bash
mdls -name kMDItemAcquisitionMake -name kMDItemAcquisitionModel -name kMDItemContentCreationDate <file>...
```

No camera make/model means stock or generated. A directory whose files all share one creation
date and carry no camera data is a stock drop or an AI batch, not photography of the class;
the same check catches generated ad creatives (studio renders, cutout dancers) that must never
be handed to a venue as pictures of a real weekly class.

What to send: 10-15 real frames — weight transfer at the moment of the exchange, one roll or
fall, a wide of the room, a group shot at the end of the open dance. Landscape and vertical,
≥2000 px on the long edge, natural light, no flash. Plus one 30-60 s vertical clip and one 15 s
clip. Phone footage is fine; shoot horizontal for anything that might play on a screen in the
venue.

Consent first: ask every identifiable participant, in writing, whether their face may be used
publicly before any of it reaches the venue's promo. This matters more for a consent-based
practice than for an ordinary event, and it is the one thing a wellness venue would rightly
hold against him.

## Terms to confirm before agreeing

Ask in writing, and keep the answers:

1. Minimum number of participants for a class to run, and who decides to cancel.
2. What has to be covered for the venue before any revenue split starts — fixed amount per
   night, or a percentage.
3. The split after the facilitator's guarantee, in numbers.
4. How and when the guarantee is paid (night of, weekly, monthly).
5. The floor surface and whether mats exist — falling is taught, so this is a safety term, not
   a preference.
6. Sound system available, or bring a speaker.
7. Access time before and after the class to set up and close down.
8. What the door price covers (class only, or class plus the open dance), and where
   registration lives.
9. Promo: which handles to tag, whether the class is presented under the venue or under Miami
   Contact Improv, and whether he can reuse the materials they make.
10. Registration cut-off, and how much notice he gets when a class is cancelled for low signups.

Flag schedule conflicts with his existing weekly series explicitly, so the venue does not
assume a night he already teaches.

Commercial read: a flat guarantee that looks small against a two-hour class plus travel is
acceptable only while the venue is building the room — and the number that decides it is the
minimum participant count, because that is the worst case where the evening is spent and
nothing is paid. If the minimum is high, renegotiate the minimum or the guarantee, not the
door price.

## Markdown to .docx

No installs needed on a Mac: convert the markdown to a minimal HTML file, then

```bash
textutil -convert docx -inputencoding UTF-8 -output out.docx in.html
```

Verify by reading the text back out of the archive
(`unzip -p out.docx word/document.xml | sed -e 's/<[^>]*>//g'`) — a failed conversion still
writes a valid file of a few KB with none of the content. Details in the `docx` skill.
