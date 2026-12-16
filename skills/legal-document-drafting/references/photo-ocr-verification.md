# Verifying document text read from photos

Trigger: the source is a camera photo of a printed document and any part of it will land in
something legally or financially binding.

## Rule

Never promote a proper noun, number, date or address from a single full-page read. Re-read those
tokens on a cropped, upscaled copy, and treat two agreeing reads as the minimum bar for a surname or
an identity number. A whole-page read is a good index and a bad witness.

The failure is not random noise, it is normalisation: an unfamiliar or rare spelling gets silently
replaced by the more common one the reader expects. That is exactly the class of error that puts the
wrong person into a legal document, and it is invisible unless you go looking for it.

## Crop-and-upscale recipe

```python
from PIL import Image
im = Image.open("page.jpg")
W, H = im.size
band = im.crop((int(0.02*W), int(0.255*H), int(0.99*W), int(0.335*H)))
band = band.resize((band.width*6, band.height*6), Image.LANCZOS)
band.save("/tmp/band.png")
```

Read `/tmp/band.png` with vision. 4x is the floor; 6x is better for Cyrillic serif on a page
photographed at ~1280px wide.

- **Find the band by walking, not guessing.** Step through 0.02-0.15 page-height bands, print what
each contains, then re-crop the one holding the line you need. Guessing the band twice wastes more
calls than one sweep.
- Ask the vision call a pointed question (surname letter by letter; is it X or Y) rather than a plain
transcription. A targeted question surfaces the distinction; a general one papers over it.
- Assume the capture is a phone photo at low resolution — a 1280x1280 page is normal. If the crop is
still ambiguous after upscaling, say so rather than picking the likelier spelling.

## Confusion classes worth checking deliberately

- Cyrillic: ш/щ, и/й, е/ё, ь/ъ, н/п, а/о, л/п.
- Latin lookalikes inside Cyrillic text: К/k, С/c, р/p, о/o, а/a, е/e, В/B, М/M, Н/H.
- Digits: 3/8, 6/5, 0/О, 1/7, 9/4 in passport, SNILS and registry numbers.
- Accidental script mixing in your own output: see the grep pitfall in SKILL.md.

## Cheap cross-checks that catch real errors

- Find the same party on a second page (signature line, notary block, or the next page's continuation)
and compare — repetitions of a name are independent reads.
- Verify an address against a public source before it enters an instrument: street and house existence,
the city raion for the address, the postal index. Letter-suffixed houses are frequently missing from
postal house lists even when they are real; a miss means "check the letter", not "the address is wrong".
- If two reads disagree, re-crop tighter and read again. Do not average, and do not pick the more
familiar spelling — a surname is a string, not a probability.
- When a name matters enough to be worth an extra call, cross-check it against anything else the user
has said or written about that person before the document goes out.
