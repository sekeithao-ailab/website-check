# Worked example: upgradewithai.co (November 2026)

Coframe scored the homepage **65 / 100** (Conversion 58, Accessibility 97, Search & AI search 91, Agent usability 54; Growth stack 0 and Speed 99 not in score). Below: every suggestion, what we did, and why. Use it as the pattern for client reports, especially the "refused" rows.

## Experiments

| Coframe experiment | What we built | Why / changes from Coframe's version |
|---|---|---|
| Hours-back calculator below the hero | Built inside the "You have the clients. You don't have the hours." section: inquiries/week, client updates/week, minutes each, and **the share an AI employee could handle as its own slider labelled "your assumption"**. Output: hours/week, hours/month, hours back/month, "illustrative estimate, not a result". | Coframe hard-coded 60%. A fixed 60% is an invented number; a visible, adjustable assumption is honest. The output is excluded from the Markdown twin. |
| Hire vs AI employee comparison table | Built into "Hiring doesn't fix a broken process" (the section already made that argument in prose), with a link to the free Hire, or Automate? diagnostic. | Every row is a claim the site already made (30 days of training included; your team keeps it or I run it). |
| Three-question "which AI employee first" finder | Its own ink section right before the role cards. Q1 what's slipping → the role; Q2 business type (context, and it signals that service and product businesses are welcome); Q3 who runs it → "Hand off" or "I run it". | Rule-based, no AI. Keyboard-safe stepping. Result links to /apply and the role's Studio section. |

## Conversion findings

| # | Coframe said | Done? | What and why |
|---|---|---|---|
| 1 | Replace the headline with the buyer + result; move "I know you're the bottleneck" to the subhead | Yes (owner chose) | H1: "AI employees for businesses with more clients than hours." The bottleneck line opens the note. Names the buyer by situation so agencies, consultancies, med spas and jewelers all see themselves (owner, 2026-11-15). |
| 2 | Rename the CTA "Book my free 20-minute audit" and make it stand out | Half | Coframe misread the page: the button goes to an application, and the audit is a separate self-serve guide. Kept "Find my first AI employee" (true to the click); the kicker now says what happens: "Apply · I reply within a few business days". Made it stand out (see 3). |
| 3 | The main button looks like a white label card | Yes | Ticket filled with the brand's bright green, ink text, larger label. |
| 4 | CTA below the fold on mobile | Yes | On phones the ticket now sits above the portrait, and the long paragraph hides (the three outcome bullets carry it). CTA bottom at 688px of an 844px screen. Also checked a 1280×760 laptop. |
| 5 | No client proof beside the CTA | Partly, honestly | No approved client quote was available, so nothing was invented. Added a true credential beside the CTA and an HTML comment marking where an approved quote goes. |
| 6 | Pricing is hidden; show offers or discounts | **Refused** | The owner's rule: prices never appear publicly. The FAQ already says how pricing works (scoped after a Strategy Session). Coframe's "free shipping" text was boilerplate for e-commerce. |
| 7 | CTA promises a match but the page never gives one | Yes | The finder (experiment 3). |
| 8 | Remove the competing "Not ready? Take the free audit" from the hero | Yes | The audit stays in the nav menu and the "Not ready to build?" section further down. |
| 9 | Add a concrete benefit strip under the intro | Yes | Three bullets that match the three roles: "New inquiries answered and good fits booked", "Weekly client updates drafted for your OK", "SOPs written and kept current". Coframe's "within minutes" was dropped (a timing promise we can't back). |

## Beyond conversion

| Coframe said | Done |
|---|---|
| A link relies on colour alone ("See the Studio") | The site's stylesheet removed all link underlines. Underlines restored for in-text links. |
| The title is 67 characters | "AI Employees for Owner-Led Businesses \| Upgrade with AI" (55). |
| A figure has no linked source | Left as is. It's the owner's own approved credential (1,200 people trained), which has no public source to link. Flagged for the owner. |
| No text version / no markdown link / no llms.txt | `agent_files.py` made llms.txt and .md twins of 8 pages; `<link rel="alternate">` added to each; deploy allowlist and `_headers` updated. |
| Accept: text/markdown | Deferred (needs a Netlify Edge Function; optional). |
| Growth stack 0 | Not changed. Analytics needs the owner's choice of tool and a privacy-policy update. Recommended: a privacy-friendly analytics tool before running any A/B test. |

## Extra issues found during the build
- 320px phones scrolled sideways (the "Take the audit →" link didn't wrap). Fixed.
- axe flagged the ticker and newsletter strip as outside landmarks. Wrapped in `<aside>`.
- A deploy guard rejects `<form>` tags without `data-netlify`; widgets use `role="group"` containers, not forms.
- "Professional services" changed to "owner-led businesses" in footers, FAQ and metadata. The share image (og-image PNG) and social banners still say "Professional Services" and need new artwork.
