# Agent readiness: making a site readable by AI

AI assistants (ChatGPT, Claude, Gemini, Perplexity) and AI agents read websites to answer questions and act for people. They do best with clean text, clear facts and a map of the important pages. None of this makes an assistant *recommend* a business. It helps assistants *describe it correctly*.

## What each piece is, in plain words

| Piece | What it is | Where it lives | Who sees it |
|---|---|---|---|
| `llms.txt` | A short plain-text guide: who the business is, what it offers, and links to key pages (and their text versions). | The site root: `example.com/llms.txt`, same place as robots.txt. | AI agents. Visitors never see it, and it isn't in the menu. |
| Markdown twins (`index.md`, `services.md`) | A clean text copy of each key page with no layout code. | Next to each page: `example.com/services.md`. | AI agents. |
| `<link rel="alternate" type="text/markdown">` | One line in each page's `<head>` pointing to that page's text copy. | Inside the HTML of each page. | AI agents. |
| robots.txt AI rules | Lines that allow GPTBot, OAI-SearchBot, ClaudeBot, PerplexityBot, Google-Extended. | `example.com/robots.txt`. | Crawlers. |
| Structured data (JSON-LD) | Machine-readable facts: Organization or LocalBusiness, services, area, FAQPage. | Inside the page head. | Search engines and assistants. |
| `Accept: text/markdown` | The server answers an agent's request for Markdown with the .md twin. Optional. | A host-level rule (e.g. Netlify Edge Function). | Agents that ask for it. |

**llms.txt is a file on the website, not a setting in the hosting dashboard.** Only the last row needs host configuration.

## Step by step

1. Run `scripts/site_check.py URL --md` and note the Agent usability findings.
2. Generate the files from the site's own pages:
   `python3 -I scripts/agent_files.py SITE_DIR --base https://example.com --name "…" --summary "…" --details "…" index.html services.html faq.html`
3. Read every generated file. It is the business's own copy, reformatted: remove anything stale, never add claims. The `--summary` and `--details` lines are written by you in the business's voice: who it's for, services, how to start, and "prices not published" if that's their rule.
4. Add the `<link rel="alternate" type="text/markdown" href="https://example.com/PAGE.md">` line to each page head.
5. Publish with the site (see hosts below).
6. Open `example.com/llms.txt` in a browser: it should show plain text, not the homepage. Rerun the check.
7. Regenerate the files whenever page copy changes.

Mark interactive widgets whose default numbers would read as facts (calculators, sliders) with `data-md="skip"` so they stay out of the text copy.

## Per host

- **Static sites on Netlify / Vercel / Cloudflare Pages / GitHub Pages:** put the files in the publish folder. If a deploy script uses an allowlist, add `llms.txt` and the `.md` twins (and only those: a site folder often holds private .md docs). On Netlify, a `_headers` file can set `Content-Type: text/markdown` for `/*.md` and `X-Robots-Tag: noindex` so the twins don't compete with the real pages in Google.
- **Next.js / frameworks:** put them in `public/`.
- **WordPress:** an llms.txt plugin (several exist; check it is maintained), or upload via the host's file manager / SFTP to the web root. Twins are optional on WordPress; llms.txt matters most.
- **Squarespace / Wix / Webflow:** root files are limited. Webflow allows hosting a file via a redirect to an asset; Squarespace and Wix may not allow a root text file. When they can't, skip llms.txt and focus on structured data, clear headings and an accurate About/Services page, and say so in the report.
- **Shopify:** use an app or a page at `/pages/llms` plus a URL redirect from `/llms.txt`; check the result loads as text.

## llms.txt shape

```
# Business Name

> One sentence: who it serves and what it does, in their words.

Who it's for, services, how pricing works, how to start (one paragraph).

## Pages

- [Home](https://example.com/): page description. Text version: https://example.com/index.md
- [Services](https://example.com/services): … Text version: https://example.com/services.md
```

## Scoring (from site_check.py)

llms.txt present (3) · markdown alternate link (2) · reachable Markdown version (3) · Accept: text/markdown (1) · ≥250 words of real text in the raw HTML (3) · structured data (2) · labelled form fields (2) · named buttons (1).
