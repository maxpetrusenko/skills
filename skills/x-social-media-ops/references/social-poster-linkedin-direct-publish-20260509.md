# Social Poster LinkedIn direct publish quirk (2026-05-09)

Context: Max asked to post the same Cap/Loom take to X and LinkedIn. X posted via `bird`; LinkedIn posted through the production `social-poster` direct LinkedIn personal connection on Contabo.

## Working path

1. Verify production Social Poster health first:
   ```bash
   curl -sS https://social.maxpetrusenko.com/api/health
   ```
   Health exposed the active LinkedIn direct connection and token refresh status.

2. If publishing from production internals rather than the UI/API session, SSH to Contabo and run inside the Coolify container:
   ```bash
   ssh -i ~/.ssh/contabo_vmi3203669_ed25519 root@173.249.52.27
   docker ps --format '{{.Names}}\t{{.Image}}\t{{.Status}}' | grep social-poster
   docker exec -w /app <container> node /app/<script>.js
   ```

3. Use the `platforms` row for LinkedIn personal:
   - type: `linkedin_personal`
   - provider: `direct`
   - authMethod: `linkedin_personal_oauth`
   - account in this run: `96946ee9-9941-47f2-9a5e-b0c3ecf50db1`

4. LinkedIn REST Posts needs an active API version header. `202401` failed with:
   ```text
   426 NONEXISTENT_VERSION Requested version 20240101 is not active
   ```
   The working version was:
   ```http
   LinkedIn-Version: 202506
   X-Restli-Protocol-Version: 2.0.0
   ```

5. For a text post with a link card, POST:
   ```http
   POST https://api.linkedin.com/rest/posts
   Authorization: Bearer <stored access token>
   LinkedIn-Version: 202506
   X-Restli-Protocol-Version: 2.0.0
   Content-Type: application/json
   ```
   Body shape:
   ```json
   {
     "author": "urn:li:person:<sub from /v2/userinfo>",
     "commentary": "post text",
     "visibility": "PUBLIC",
     "distribution": {
       "feedDistribution": "MAIN_FEED",
       "targetEntities": [],
       "thirdPartyDistributionChannels": []
     },
     "lifecycleState": "PUBLISHED",
     "content": {
       "article": {
         "source": "https://cap.so",
         "title": "Cap — open source Loom alternative",
         "description": "Open source screen recording..."
       }
     }
   }
   ```

6. The create response may have an empty body; read the post URN from response header `x-restli-id`.

7. Do not rely on `GET /rest/posts/{encodedUrn}` for verification. It can fail even after a successful create:
   ```text
   403 ACCESS_DENIED Not enough permissions to access: partnerApiPostsExternal.GET.20250601
   ```
   Verify by opening/scraping the public URL instead:
   ```text
   https://www.linkedin.com/feed/update/<x-restli-id>/
   ```
   Scrapling public fetch returned the full post text and link card in this run.

## Pitfalls

- Existing Social Poster source may still contain `LinkedIn-Version: 202401`; patch to `202506` before relying on native LinkedIn provider code.
- Clean up one-off scripts copied into `/app` after publishing so they do not become accidental tooling debt.
- Treat manual production publish scripts as real public writes: verify account row, text, link card, and public readback before reporting success.
