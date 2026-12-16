# Paste-ready preview with hosted images

Use this recipe when Max needs to copy an article and its images from a preview into
the Medium editor. A local `assets/...` URL is reachable only from the local preview
host; it cannot carry an image into Medium. A text-only review may remain local.

The shared V6 framework controls article content and formatting. This file covers
image transport only. It does not require a fixed aspect ratio, overlay treatment,
summary block, heading, ending, or image score. Choose a crop that keeps the subject
legible and matches the article's actual visual need.

## Workflow

1. Keep the source article on relative local asset paths. Preserve the untouched
   source files and record provenance, permission/license, and the selected crop.
2. When a paste artifact needs public images, upload each selected image through the
   configured hosting path. Never place credentials or delete hashes in article
   files, logs, prompts, or handoffs.
3. Build `article-medium.md` from the exact final article version by replacing only
   the intended local image references with hosted URLs. Keep text, links, headings,
   code blocks, and list structure unchanged. Assert that each hosted URL returns
   image bytes with the expected content type.
4. Regenerate `preview.html` from the hosted artifact with the package renderer. Do
   not append staging or review notes to the served article.
5. Verify the served page's title, article-unique text, links, and every image URL.
   A 200 response without the current article markers is a failure. Inspect the
   image itself when a crop, darkness, baked-in text, or provenance is material.
6. If Max needs remote access to a local review server, bind it deliberately to
   `0.0.0.0`, verify the intended package is being served, and report that it is a
   review copy. Stop the server when the handoff is complete if it is no longer
   needed.

## Artifact boundary

The source Markdown remains the evidence and review artifact with local relative
assets. The hosted `article-medium.md` and its generated preview are transport
artifacts. Rebuild both after any source or image change, recompute the final
article hash, and do not treat a hosted preview as proof of Medium transfer or
publication. Inspect the actual Medium draft before claiming the paste worked.
