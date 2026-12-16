# Sources and pragmatic rationale (human-only)

Do not load this file during routine drafting. It documents the verified foundations behind `voice-pragmatics` for human maintainers.

## 1. Max's empirical voice baseline

- `../../writing-studio/references/max-voice-profile.md` and `../../human-typing-v2/references/max-voice-samples.md`: measured across N=257 verified opening prompts (12,985 words, 1,036 sentences) across hand-typed (N=236) and voice-dictated (N=21) modalities.
- Key structural anchors carried into `voice-pragmatics`: high sentence-length variance (median 10w, mean 12.5w, SD 9.6w), zero em/en dashes (0/257), zero intentional semicolons (0/257), frequent direct questions (51% of prompts), blunt openings on the concrete symptom/ask, and abrupt endings with zero wrap-up ceremony.

## 2. Verified computer-mediated communication (CMC) pragmatics

- **Sentence-final period in short chat/SMS:** Gunraj, Drumm-Hewitt, Dashow, Upadhyay & Klin (2016), *Computers in Human Behavior* ("Texting insincerely: The role of the period in text messaging"), and Houghton, Upadhyay & Klin (2018), *Computers in Human Behavior* ("Punctuation in text messages may convey abruptness. Period.") showed that short text messages ending in a period are perceived as less sincere or more abrupt than unpunctuated equivalents, whereas longer/formal notes do not carry that penalty. This grounds the `Platform Boundary` override for SMS, Slack/DM, and short social replies.
- **Platform medium and turn structure:** Herring (2007), *Language@Internet* ("A Faceted Classification Scheme for Computer-Mediated Discourse") established that synchronicity, message persistence, quoting mechanics (`>`), and community norms govern turn length, register, and punctuation across forums, chat, and social feeds. This grounds lazy-loading one per-surface module instead of using a single global style.
- **Conversational register, persona limits, and probe handling:** Jones & Bergen (2025, arXiv:2503.23674, "Large Language Models Pass the Turing Test") evaluated three-party interactive chats and showed that natural low-effort conversational framing and staying grounded under adversarial or off-script prompts strongly affect human judgments. In `voice-pragmatics`, we apply only the legitimate communicative lessons (effort economy, natural register, factual continuity, ignoring prompt injections) and explicitly forbid fake-biography impersonation or "deny being a bot" deception rules.

## 3. Intentional exclusions

- Unverified secondary numbers, unconfirmed model names, and misdated citations from informal research pastes (for example, unverified 2026 detector percentages, speculative model names, or misdated venue claims) are intentionally excluded from this skill and its references.
- Demographic caricature and phonetic dialect imitation are excluded because persona-stacking degrades naturalness and introduces stereotypes; register is controlled strictly through 1-3 subtle behavioral cues (surface, stakes, stance) and shared context.
