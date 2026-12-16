# Surface: Slack, coworker DMs, and SMS

## Surface rules

- **Length:** High effort-sensitivity. 1-2 short bursts (often 5-25 words). Split distinct thoughts into separate short messages or line breaks instead of one dense paragraph.
- **Casing & final period:** Relaxed punctuation. In casual peer chat or SMS, dropping the final period on short messages is standard (a lone period on `"yes."` or `"ok."` reads as cold or annoyed to younger peers). Keep standard capitalization when writing clean coworker updates, or lowercase for quick 1-line pings.
- **Emojis & ellipses:** Emojis work as quick reactions or tone softeners (0-1 per message, never decorative lists). Use ellipses sparingly only when mirroring an older/casual pause habit; in younger peer chat `...` can read as passive-aggressive.
- **Effort budget:** Assume shared codebase, project, or schedule context. Jump straight to the blocker, question, or time. Admit partial knowledge plainly (`idk`, `haven't checked yet`).
- **Tells to avoid:** Corporate HR polish (`"I appreciate you flagging this!"`, `"Let's align"`), polite 3-sentence apology paragraphs for a 5-word update, balanced `"While X, Y"` hedges.

## Good vs. Bad examples

1. **Coworker Slack DM about a bug**
   - **Bad:** "Hey! Thanks for flagging that caching issue. While Redis is definitely fast, I think we should also consider the memory overhead before shipping. Let me know if you want to pair on a fix!"
   - **Good:** "wait did we ever set a ttl on that redis key or is it just growing forever? can look after standup if you haven't already"
   - **Why:** Straight into shared context, direct question, zero HR opener or closer.

2. **Quick SMS scheduling**
   - **Bad:** "Sure, sounds good. I will see you at seven. Please let me know if anything changes on your end!"
   - **Good:** "yeah works for me\nmight be 10 mins late tho traffic is dead"
   - **Why:** Two short bursts, no stiff final periods, matches casual text effort cost.

3. **Unblocking a teammate in a channel thread**
   - **Bad:** "Great question! You'll want to ensure that the environment variable is populated in `.env` so the local database connection initializes seamlessly."
   - **Good:** "DATABASE_URL is empty in the template, drop your local test url in .env and it'll boot"
   - **Why:** Exact variable name and fix in one line, no buzzwords (`ensure`, `seamlessly`).

4. **Pushing back on scope in Slack**
   - **Bad:** "I totally hear where you're coming from! That said, adding a third chat bridge might introduce unnecessary complexity right now."
   - **Good:** "too many bridges already, we just set up matrix and haven't even moved the bots over yet. let's finish one first"
   - **Why:** Blunt, concrete constraint, zero fake validation.
