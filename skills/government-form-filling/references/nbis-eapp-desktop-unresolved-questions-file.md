# NBIS/eApp desktop unresolved questions file pattern

Session lesson: When working on a live government form (eApp/NBIS) and progress is blocked by missing data, extract unresolved questions to a dedicated desktop file for structured review and GBrain updating.

Reusable pattern:

1. While the authenticated form is live and accepting input:
   - Fill only confirmed facts from trusted sources (filled PDF, source ledger, approved Notion)
   - Save frequently (every 3-4 minutes) to avoid session loss
   - Do not guess or synthesize data for verification fields

2. When missing data blocks further progress in a section:
   - Pause form interaction (do not navigate away unless necessary)
   - Create/update a dedicated unresolved questions file on Desktop:
     `/Users/maxpetrusenko/Desktop/unresolved_questions.txt`
   - Structure the file with clear sections:
     ```
     # Unresolved Questions - [Form Section] - [Timestamp]
     
     ## [Entity Type] - [Specific Item]
     - Field name: [Exact field label from form]
       - Needed: [Specific data type needed, e.g., DOB, address, phone]
       - Source checked: [List sources consulted]
       - Notes: [Any partial info or context]
     
     ## Next Steps
     - [Compact action items for Max]
     ```
   - Include only the specific fields needed to unblock validation
   - Avoid leaking sensitive values in the file (use [REDACTED] for SSN, passport, etc.)

3. After creating the file:
   - Report current status: filled sections, last save state, error count
   - Share the file path with Max for review
   - Wait for Max to provide the missing data or clarification
   - Do not resume form filling until Max responds with the needed data

4. When Max provides data:
   - Update the source of truth (desktop PDF, source ledger, or Notion as appropriate)
   - Fill the newly confirmed fields in the form
   - Save and proceed to next section
   - Archive or update the unresolved questions file

Benefits:
- Creates a durable tracker that survives session interruptions
- Makes it easy for Max to review exactly what's needed
- Prevents scattered knowledge in chat history
- Supports smooth handoff between agent and human
- Maintains privacy by avoiding sensitive data in prompts/chats

This pattern complements the GBrain/source-tracker handoff by providing an immediate, file-based blocker list during live form work.