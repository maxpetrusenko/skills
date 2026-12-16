# Reconstructing a document from a packet of phone photos

Source packets for this class of work usually arrive as loose phone photos, not a PDF. Reconstruct the text in document order before drafting anything, or the instrument inherits a split sentence and a duplicated clause.

## Per-image extraction

- One vision call per image, with an explicit instruction to preserve line breaks, headings, numbering, page numbers and catchwords, and to state whether the image is a single page or a **two-page spread with a cut-off column**.
- Ask for the printed page number as a separate field so you can order the set without guessing from filename timestamps.
- Exclude running heads, page numbers, and catchwords from the reconstructed body text.

## Spreads duplicate a page you may already have

A photo of an open document captures the facing page with its column cut mid-line. Before merging that fragment:

1. Check whether another, cleaner photo in the packet already covers that page in full (a spread photo is usually accompanied by individual page shots).
2. If it does, **drop the fragment**. Merging it produces a duplicated paragraph that a spot-check of the document head will not reveal.
3. If it does not, keep the fragment but mark it as partial in the working notes so the draft does not treat a cut clause as complete.

## Stitch by catchwords, not by filenames

A printed book page ends with the first word of the next page under the last line (`Калу-` … next page opens `га`). Match each catchword against the head of the following photo:

- A catchword that does not match means a page is missing or the order is wrong. Stop and re-inventory before drafting.
- A catchword that is also a running-head repeat can be a red herring; confirm continuity by reading the actual clause, not only the catchword.
- Stitching this way is how you demonstrate that no operative sentence is split across two photos — worth stating in the reply, because a split sentence in an instrument is a defect.

## Identity data from a photo of an ID

Ask for a fixed field list in one call: full name, DOB, place of birth, citizenship, sex, document type, series and number, issuing authority, issue date, expiry, record number, registered address; request exact digits and formatting; and ask what kind of document it is. Then:

- Cross-check the document number against the **MRZ line**, which comes back verbatim and is a free independent check.
- Treat fields the document simply does not have as absent, not as zero — a Ukrainian international passport carries neither a registration-address field nor a patronymic field, so the registered address has to come from another document and the patronymic stays out of the instrument until the user supplies it. Do not let a later draft reintroduce a component the ID does not print.
- Record which file each value came from; the user will ask.

## Re-read proper names and numbers at high zoom

A single whole-image vision pass is not reliable for printed surnames, initials and digit strings: it swaps confusable Cyrillic letters (щ/ш, и/й, ь/ъ) and can attach a correct name to the wrong person. Before a name or number goes into an instrument:

1. Crop the horizontal band holding the line, over-sizing it so neighbouring lines are visible for context.
2. Upscale 4–6× with `Image.LANCZOS` and save as PNG — the upscale, not the crop, is what makes small phone-photo type legible.
3. Ask the vision model to spell the surname letter by letter and to choose between the candidate spellings explicitly.
4. Read the bands above and below as well, so you know which paragraph and which party the line belongs to.

```python
from PIL import Image
im = Image.open(src); W, H = im.size
box = (int(0.02 * W), int(0.26 * H), int(0.99 * W), int(0.34 * H))
c = im.crop(box)
c = c.resize((c.width * 6, c.height * 6), Image.LANCZOS)
c.save(out)
```

Say so in the reply when a name was corrected this way — it is a change to a legal document, and the user needs to know which line drove it.

## Delivering the transcription

- Emit `.docx` with `python-docx` and keep a `.txt` twin of the same blocks. Mirror the source's typography (serif, justified, first-line indent) for a legal/official document rather than leaving the Word default.
- Verify the write by reading the `.docx` back with `read_file` — it extracts automatically, so a block count plus a check that the last block is the real closing block is real verification.
- Keep the build script in the working folder. Re-running it after an edit is the fastest correction path, and it is the artifact to hand over if the user wants a change.
- Stop the transcription and the drafted instrument from looking alike. Prefix the transcription (`source_ocr_...`) or park it in a subfolder, and name the new instrument for what it is, so "which doc do I check?" never comes up.
