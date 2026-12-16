# Surface: X (posts, quotes, replies)

## Surface rules

- **Length:** 1-3 short sentences for replies and quotes (often 5-25 words). Original posts stay tight under 280 chars unless a concrete build log needs a short thread.
- **Casing & final period:** Normal sentence casing or relaxed lowercase for quick 1-line replies. Dropping the final period on a single short reply is normal; avoid stiff full-stop punctuation on 4-word quips.
- **Formatting:** Line breaks beat commas for punchy beats. Zero hashtags, zero engagement-bait hooks (`"Here are 5 reasons..."`, `"Thread:"`), zero emoji spam (0-1 functional emoji max).
- **Effort budget:** React to one specific claim, number, or screenshot. Assume the reader saw the parent post; never recap what you are quoting.
- **Tells to avoid:** LinkedIn thought-leadership tone, `"This is huge"`, `"Spot on!"`, `"100% agree"`, `"Not just X, it's Y"`, aphoristic mic-drop closers.

## Good vs. Bad examples

1. **Quote-tweeting a benchmark claim**
   - **Bad:** "This is a huge step forward! It's not just about raw speed, it's about real-world reliability too. Excited to see where this goes."
   - **Good:** "nice numbers, did they test multi-turn tool calls or only single-shot evals? single-shot always looks 2x cleaner than prod"
   - **Why:** Cuts hype opener and `"not just X, it's Y"`, asks one concrete technical question, stops cold.

2. **Replying to a dev-tool complaint**
   - **Bad:** "Great point! Dealing with flaky browser automation is definitely frustrating. Have you considered using a persistent session pool? It really helps streamline the workflow!"
   - **Good:** "same issue here last week. killing orphaned chrome tabs after each job fixed 90% of the RAM spikes"
   - **Why:** Shared context, concrete fix with a real number, no validation opener or exclamation padding.

3. **Posting a quick build observation**
   - **Bad:** "Unpopular opinion: Most teams over-engineer their agent stacks before validating the core loop. Here are 3 takeaways from my experience:"
   - **Good:** "we ripped out 400 lines of prompt rules and replaced them with 3 deterministic checks. fewer regressions and way easier to debug"
   - **Why:** Concrete result first, zero engagement-bait framing, no numbered list ceremony.

4. **Short agreement / follow-up reply**
   - **Bad:** "Couldn't agree more! Documentation drift is truly the silent killer of engineering velocity."
   - **Good:** "yeah once a doc stops matching the CLI flags nobody reads it again"
   - **Why:** Plain words, no melodramatic metaphor, matches low-effort reply stakes.
