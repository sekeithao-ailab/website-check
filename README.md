# website-check

A Claude skill that audits a business website like a conversion-rate expert, then builds the fixes. Part of the AI Visibility checker from Upgrade with AI.

It scores **Conversion, Accessibility, Search & AI search and Agent usability** (plus Growth stack and Speed, shown but not in the score), finds what is costing the page conversions, designs three ready-to-test experiments, writes `llms.txt` and Markdown versions so AI assistants can read the site, and fills a client-ready report.

## Install

Copy or clone this folder into a skills directory:

- One project: `<project>/.claude/skills/website-check/`
- Every project: `~/.claude/skills/website-check/`

Then ask Claude: "run the website check on https://example.com".

## What's inside

| Path | What it does |
|---|---|
| `SKILL.md` | The workflow and the hard rules (no invented proof, owner's rules beat the audit, no paid calls without OK) |
| `scripts/site_check.py` | Free automatic checks (standard library only): `python3 -I scripts/site_check.py URL --md` |
| `scripts/agent_files.py` | Writes `llms.txt` and a `.md` twin of each page from local HTML |
| `references/conversion-rubric.md` | 16 weighted conversion checks, each with why and source |
| `references/agent-readiness.md` | llms.txt and friends explained, per host (Netlify, WordPress, Squarespace, Shopify…) |
| `references/taste.md` | The design and copy standard for building fixes |
| `references/case-upgradewithai.md` | Worked example: a Coframe audit of upgradewithai.co, what was done, refused, and why |
| `references/sources.md` | Public sources findings may cite |
| `assets/report-template.html` | The client report; fill one data object |

Requirements: Python 3.9+. Browser checks use Claude's Playwright tools and axe-core from cdnjs.
