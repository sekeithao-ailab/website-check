---
name: website-check
description: Audit a business website the way a conversion-rate expert would, then build the fixes. Scores Conversion, Accessibility, Search & AI search, and Agent usability (plus Growth stack and Speed, not in the score); finds what is costing the page conversions; designs three ready-to-test experiments; writes llms.txt and Markdown versions so AI assistants can read the site; and produces a client-ready report. Use when someone says "check this website", "audit my site", "website score", "why isn't my site converting", "AI visibility check", "make my site readable by AI", "llms.txt", "CRO review", or "run the website check on [URL]". Part of the AI Visibility checker from Upgrade with AI.
---

# Website check

A repeatable audit plus a fix plan for one website, built from how upgradewithai.co was audited (by Coframe) and rebuilt in November 2026. The method is: **measure what can be measured, judge what needs judgment against a written rubric, then prove the fix with a working prototype.** Every finding says where it is on the page, why it matters, and what test to run.

Two modes:
- **Client audit**: someone else's site. Output is a report (and optionally the prototypes). Nothing is changed on their site.
- **Own site / build**: a site you control. Output is the report plus the actual changes, verified in a browser, never deployed without the owner saying "deploy".

## Hard rules (read first)

1. **Never invent evidence.** No made-up testimonials, client logos, ratings, results, lift percentages, or "X tests in our history." Coframe can cite its own test history; we cannot. Cite only public, checkable sources (references/sources.md). Untested ideas are labelled assumptions.
2. **The owner's rules beat the audit.** Before recommending a change, check the business's own constraints (PRODUCT.md, brand guide, CLAUDE.md, or ask). Example: Coframe said "show pricing"; Upgrade with AI never publishes prices, so we did not. Put rule conflicts in the report as "Not recommended for you, and why."
3. **Correct the auditor when it misreads the page.** Coframe proposed "Book my free 20-minute audit" for a button that leads to an application form. Wording must stay true to what the click does. Read the destination before rewriting any CTA.
4. **Calculators and widgets show the visitor's own numbers.** Any assumption (like "an AI employee handles 60%") is a visible, adjustable, labelled slider, with "illustrative estimate, not a result" beside the output. Mark the widget's output `data-md="skip"` so default numbers never reach the Markdown version as facts.
5. **No paid API calls without the owner's OK.** The checks here are free. The AI-answers snapshot (asking ChatGPT, Claude, Gemini, Perplexity) costs money per run: confirm first (see "AI answers" below).
6. **Privacy:** only the business name, website and area go into any outside tool. Never a person's name or email.
7. **Deploy only on "deploy".** Commit with the owner's configured identity.

## Workflow

### 1. Intake (2 minutes)
Get: URL, what the business sells and to whom, the one action the homepage should drive (and where that click goes), 2–3 competitor URLs (or find them), and any rules (no prices, words to avoid, proof they have permission to use). If the site is the user's own, load its PRODUCT.md / brand docs.

### 2. Automatic checks (free)
```bash
python3 -I scripts/site_check.py https://example.com --md         # readable
python3 -I scripts/site_check.py https://example.com --out raw.json
```
Scores Search & AI search, Agent usability, static accessibility basics, Growth stack and Speed. Every failed check carries the finding, why it matters and its source. (Works on `http://localhost:PORT/` for a local build.)

### 3. Browser checks
With the Playwright tools, at 1440×900, 1280×760 (small laptop) and 390×844 / 320×640 (phones):
- Screenshot the first viewport. **Is the primary CTA visible without scrolling at every size?** (Coframe's mobile finding.)
- Check for horizontal scroll: `document.documentElement.scrollWidth > innerWidth`, then find the element.
- Run axe-core (load `https://cdnjs.cloudflare.com/ajax/libs/axe-core/4.10.2/axe.min.js`, then `axe.run` with tags `wcag2a, wcag2aa, wcag21aa, wcag22aa, best-practice`). Accessibility score = 100 − (critical×15 + serious×8 + moderate×3 + minor×1) per distinct rule, floor 0.
- Speed: PageSpeed Insights is the real number (free, the owner may run it at pagespeed.web.dev); the script's speed check is a rough flag only.

### 4. Conversion review (judgment, scored)
Read the page top to bottom as the buyer, then score it against **references/conversion-rubric.md** (16 checks, each pass / partial / fail, weighted). Write each problem in the Coframe format:

> **[Title that states the problem]** · impact High/Medium
> **Today:** "[exact text or element on the page]". **If we** [change], **more visitors will** [action] **because** [reason].
> **Test:** [one concrete change you could A/B test].
> **Sources:** [public sources only]

### 5. Competitors
Read 3 competitor homepages. Note only what changes a recommendation (e.g. "both competitors show a named client result above the fold"). No scraping beyond the homepage.

### 6. Three experiments
Pick the three highest-impact ideas a developer could ship in a day. For each: a title, a one-line why, **What changed**, **What we assumed**, **What we'd test next**, and a working prototype placed on a copy of their page (own site: in the real code). The three that worked for upgradewithai.co are in references/case-upgradewithai.md: a time-cost calculator, a "hire vs. us" comparison table, and a three-question finder that recommends one named offer.

### 7. Make the site readable by AI (Agent usability)
```bash
python3 -I scripts/agent_files.py SITE_DIR --base https://example.com --name "Business" \
  --summary "One sentence in their words." --details "Who it's for, services, how to start." \
  index.html services.html faq.html
```
Writes a `.md` twin of each page plus `llms.txt` at the site root. Then add `<link rel="alternate" type="text/markdown" href="…/page.md">` to each page head, make sure the deploy includes the new files, and check robots.txt lets AI crawlers in. Full explanation, including hosts (Netlify, WordPress, Squarespace, Wix): references/agent-readiness.md.

### 8. Build it (own site) to the taste standard
Follow references/taste.md. In short: the brief and brand win; the offer is the H1; the hook can live in the subhead; one primary CTA that reads as a button and sits above the fold on phones; proof beside the CTA (real only); one visual per section; thin rules instead of cards; no eyebrow labels; every interactive widget keyboard-usable; verify by looking at real renders at every size, then rerun the checks and axe.

### 9. Report
Fill the JSON block (`<script type="application/json" id="report-data">`) in **assets/report-template.html**, written with `json.dumps(data).replace("<", "\\u003c")` so text quoted from a client page can't break out of it (scores, three experiments, ranked conversion findings, "beyond conversion" checks, competitors, "not recommended for you" list, next steps). Publish it as an artifact or save it as a file. Written for the business owner: plain words, no jargon without a one-line explanation.

**Website score** = average of Conversion, Accessibility, Search & AI search and Agent usability. Growth stack and Speed are shown but not in the score. Labels: 95+ Excellent, 85–94 Good, 50–84 Needs improvement, under 50 Poor.

### 10. AI answers (optional, paid; part of the AI Visibility checker)
The free snapshot (3 questions × ChatGPT, Claude, Gemini, Perplexity: mentioned? details right? who was named instead?) is done by hand from the AI Visibility Desk until the API runner exists (plan: `docs/PLAN-ai-visibility-checker.md` in the Claude projects folder). Never run paid API calls without the owner's OK. Never promise anyone will be recommended.

## Files
- `scripts/site_check.py`: automatic checks, JSON or Markdown out. Standard library only.
- `scripts/agent_files.py`: Markdown twins + llms.txt from local HTML.
- `references/conversion-rubric.md`: the 16 conversion checks, each with why and source.
- `references/agent-readiness.md`: llms.txt and friends, step by step, per host.
- `references/taste.md`: the design and copy standard for building fixes.
- `references/case-upgradewithai.md`: worked example. Coframe's findings, what we did, what we refused, and why.
- `references/sources.md`: the public sources findings may cite.
- `assets/report-template.html`: client report.
