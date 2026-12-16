# Single-function API exercises (paginated JSON / REST tasks)

Round shape: one problem statement, one function signature, a public JSON API that is paginated, a formula
to compute per record, and a single return value. Typical of timed assessment platforms and of the
"call an API and rank the results" screens in FDE loops. The whole round is 15-40 lines of code, so the
score comes from getting the shape right in one pass and from not silently returning a plausible wrong
answer.

## Handoff format (locked preference)

When Max sends a screenshot of one of these and asks for the task:

1. **Statement first, as text.** Strip the platform chrome (buttons, language dropdown, timer, test-result
   bar) and give the statement, the response schema, and the formula verbatim. Do not paraphrase the
   formula and do not add strategy commentary before it.
2. **Starter code exactly as the page shows it**, translated to the language he named, body empty. The
   signature, the parameter types, and any `main`/`readLine` harness are part of the task, not filler.
3. **No solution unless he asks for one.** He asks for the task and the code; a filled-in function is the
   wrong deliverable and he will say so. A solved copy can sit in a separate file for later comparison,
   named apart from the task file.
4. **"Just the main function" means only the harness**: the `main()` with its stdin/`readLine` plumbing and
   the `OUTPUT_PATH` write, no helper and no algorithm. Answer with that block alone.

## Host anonymization

He sometimes wants the endpoint replaced with a placeholder so the exercise can be saved or shared without
naming the platform. Do it at the top of the file, and keep the code runnable:

```js
const BASE_URL = process.env.BASE_URL || 'https://api.example.com/football_teams';
```

Say plainly which copy is which: the practice copy keeps the env override, and the graded submission must
hardcode the real host because nothing sets `process.env.BASE_URL` in the grader. A placeholder that is
still in the file at submit time is the single most expensive mistake in this round — the request goes to a
real DNS name that answers with an error page, so the failure surfaces as an HTTP status inside the
helper's status check rather than as a connection error, and the stack trace points at the check, not at
the URL line.

## Recipe

1. Read `total_pages` from the first response, then loop `page = 1..total_pages`. Never assume one page and
   never hardcode a page count.
2. Filter by league inside the loop or rely on the API's filter; do not fetch everything and hope.
3. Compute the score with explicit `Number(...)`/`float(...)` coercion. Aggregate fields arrive as numbers
   in the sample JSON and as strings often enough to matter.
4. Keep the best value plus its name; no sort of the whole set.
5. Ties are almost never specified. Keep the first maximum in API order and say so in the handoff — do not
   invent a tie-break rule silently.

## Pitfalls that have cost real points

- **`?? 0` hides a misspelled field.** `club.number_of_champions_league_won` vs
  `club.number_ofchampions_league_won` resolves to `0` instead of throwing, so the formula quietly drops a
  term. Checked against the real EPL data, the typo moved the winner's score 90 → 93 and left the ranking
  unchanged: one sample test passes, another league fails. Copy field names from the example payload in the
  statement, character by character, and never rely on a null guard to catch a typo.
- **The page counter inside the inner loop.** Incrementing `page` where you iterate clubs skips records and
  exits early. `page++` belongs after the `for`, before the `while` test.
- **CRLF input.** The harness splits on `\n`, so the league string keeps a trailing `\r` and lands in the
  query string as `%0D`, returning an empty dataset. Trim the string argument; trim the numeric one too
  before parsing.
- **Ties and float weight.** `weight` is a double; do not round intermediate scores.

## Verification when the host is anonymized

A placeholder host means the real endpoint cannot be a test. Stand up a two-page mock that returns the same
schema and includes a record that wins at one weight and loses at another, then assert the winner flips:

```js
// mock: 3 clubs over 2 pages, page size 2
// w=1 -> Gamma (20-4+1=17) beats Beta (8-0+5=13)
// w=5 -> Beta  (8-0+25=33) beats Gamma (20-4+5=21)
```

Two weights, opposite winners. That proves pagination, the arithmetic, and the comparison in one run, and
it is the only evidence available once the real host is out of the file. If the real endpoint is reachable,
run it too and quote one real club name plus its score.

## Read-back for an answer

Give the statement, the code, and the exact command that reproduces a result. If a helper was involved
(`getJson`, a status check), name the line where a failure would surface and what it would mean — that is
the difference between "it threw" and "it went to the wrong host".
