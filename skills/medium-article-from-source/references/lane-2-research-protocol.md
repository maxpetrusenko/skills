# Lane 2 Research Protocol

**Purpose:** Verify statistical claims from a transcript before drafting. Lane 2 outputs are raw research artifacts — not article prose. Drafters read the ledger to know what numbers are solid, which are overstated, and what needs qualification in the article.

---

## When Lane 2 applies

Any time a transcript contains: statistics, percentages, comparative claims ("X tripled since 2008"), survey results, or data points Brooks cites from studies. Lane 1 extracts the moments; Lane 2 verifies the numbers.

---

## Lane output file

```
research/lane-2-stats-data-claims.md
```

under the article package dir, e.g.:
```
medium-automation/articles/<slug>/research/lane-2-stats-data-claims.md
```

---

## Per-claim entry format

```markdown
## Claim N: [one-line description]

**Transcript context:** Brooks says: "..."

**Verdict:** VERIFIED | QUALIFIED | DISPUTED | UNSUPPORTED

**What Brooks said:** [exact figure]

**What the research shows:** [credible sources found, with exact numbers]

**Credible source:** [Author, Year. "Title." Journal/Source. DOI/URL]
```

**Verdicts:**
- **VERIFIED** — directly supported by primary source with matching figure/methodology
- **QUALIFIED** — directionally supported but figure overstated, methodology weak, or context differs
- **DISPUTED** — better data contradicts the claim
- **UNSUPPORTED** — no credible source found for the specific claim

---

## Research sources to check (in priority order)

| Claim type | Sources |
|---|---|
| Phone/screen time | Dscout Mobile Movement Report (n=6,021), BankMyCell/Asurion (note methodology weakness), Apple Screen Time data, academic surveys |
| Depression/anxiety trends | CDC NCHS Data Briefs, NIH/NIMH, Our World in Data (Roser et al.), APA Stress in America |
| Porn consumption by gender | Pornhub Insights annual reports, Google Trends/Stephens-Davidowitz, academic consumption studies |
| Couples meeting online | **Rosenfeld, Thomas & Hausen (2019) PNAS** — this is the gold-standard source; always cite this directly |
| Meaning/meaninglessness as predictor | Steger et al. (2006 JCP), Peterson & Seligman VIA, longitudinal studies (Windgassen et al. BMJ Mental Health, 2022) |
| McGilchrist hemispheric lateralization | McGilchrist (2009/2019) "The Master and His Emissary" — not a peer-reviewed study; frame as his framework |

---

## Session notes from 2026-08-14 (Arthur Brooks / Modern Wisdom)

**Key finding — 62% couples online:** Brooks's strongest claim. Directly confirmed by:
Rosenfeld MJ, Thomas RJ, Hausen S (2019). "Disintermediating your friends." *PNAS* 116(36):17753–17758. DOI: 10.1073/pnas.1908630116

**Key finding — 205 phone checks/day:** Widely cited but methodologically weak (Asurion 2016, n=unknown, online panel). Dscout (2019, n=6,021) gives ~2,617 touches/day median; screen unlocks lower. Brooks overstates. Qualify in article.

**Key finding — depression tripled / anxiety doubled since 2008:** Directionally supported but overstated. NCHS Data Brief 457 shows adolescent MDE doubled (~8.5% → ~16.9%), not tripled. Adult rates up significantly but less dramatic. Qualify.

**Key finding — 85% of porn consumed by men:** Direction supported (~70–80% from Pornhub). 85% is high-end but plausible. Qualify.

**Key finding — meaninglessness #1 predictor:** Broadly supported in psychological literature. "Number one" is a simplification — genetic, trauma, social isolation are also major. Frame as a top *modifiable* psychological predictor.
