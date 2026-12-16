# Free-standing local Medium-formatted preview

Use this recipe when Max needs a local URL or a self-contained HTML artifact that
renders an article with real headings, paragraphs, links, lists, code blocks, and all
selected images. It is a viewable review artifact, not a deploy or publication proof.

## Renderer limits

- `scripts/render_standalone_preview.py` is a plain structure preview. Confirm its
  supported Markdown before using it for a package with code blocks or complex links.
- `scripts/medium-local-preview.py` may omit body images or leave unsupported inline
  Markdown literal. Inspect the generated HTML rather than assuming its output is
  complete.
- For a faithful offline page, use a renderer that parses the current article
  Markdown and base64-embeds every referenced local asset.

## Reliable recipe

1. Read the current framework before interpreting the article structure. Preserve the
   document's actual title, optional H3 subtitle, headings, paragraphs, inline links,
   fenced blocks, simple lists, and images. Do not insert a summary block, fixed
   ending, or legacy heading merely to satisfy an old preview template.
2. Parse fenced blocks before paragraph joining or inline formatting. Escape block
   content as literal text and keep Markdown-looking content inside inline code
   literal. Render fences as `<pre><code>...</code></pre>`.
3. Convert inline links to `<a>` elements only after escaping text safely. Resolve
   each local image and base64-embed it when producing a self-contained `file://`
   artifact. Keep generated images distinguishable from source frames.
4. Compare the generated output with the Markdown: every code block, heading, list,
   inline link, and image must survive. Verify the number and decoded text of code
   blocks, and confirm there are no leaked fence markers, language labels, table
   artifacts, or horizontal overflow.
5. Inspect the page at desktop width and a narrow mobile width. Record any renderer
   limitation instead of silently editing generated HTML.

The article's actual image and ending requirements come from the shared framework;
this preview recipe supplies transport and rendering mechanics only.
