# Taste: the standard for building fixes

How upgradewithai.co was designed and rebuilt (impeccable skill, Nov 2026), written so it applies to any client site. If the client has a brand guide, it wins over everything here except the honesty rules.

## Before touching anything

- **The brief wins.** Keep the client's palette, fonts, voice and look. A fix that drags their site toward our taste is a failure.
- **Refine, don't redesign** unless asked. Keep their copy, offers and facts; ask before replacing factual copy or adding claims.
- **Pick the page's mode.** A homepage is *Persuade*: earn attention, then action. A dashboard or form is *Operate*: clarity beats expression.
- Read the destination of every CTA before rewording it.

## Copy

- The offer is the H1 (buyer + result). The clever hook can live right under it.
- Name the buyer by **situation** ("businesses with more clients than hours"), then give a short, wide example line so adjacent fits don't rule themselves out. Don't list every industry.
- Tease the situation, never the visitor. Sell the pain they already feel (slow replies, stuck proposals, stale SOPs), not fear of falling behind.
- Short sections, each ending on a line that pulls into the next.
- Outcomes over features; no numbers without a source; label assumptions.
- Plain words. No hype vocabulary (unlock, revolutionary, game-changing, skyrocket, cutting-edge, synergy, leverage, disrupt). Watch AI tells: "it's not X, it's Y" reveals, "no X, no Y, no Z" lists, sentences trailing extra comma clauses.
- Respect the owner's word rules (e.g. Upgrade with AI says "business", never "firm"; no prices; no payment terms in public copy).

## Layout and visuals

- One idea and one visual per section. Colour lives in full-width bands; the rest is the base colour with thin rules.
- Thin rules instead of boxes and cards. Never nested cards. No same-size icon+heading+text card grids as the page structure.
- **No eyebrow labels above headings.** The heading carries itself.
- No gradient text, decorative glass, thick coloured side borders, or hard offset shadows unless the brand already uses them.
- Real photography of real people; product UI layered on photos beats stock illustrations.
- One authored motion moment (usually the hero); everything else static. Respect `prefers-reduced-motion`.
- Theme the browser surfaces too: selection colour, focus rings, underline offsets, tabular numerals in data.

## Conversion objects that worked (upgradewithai.co)

- **Poster hero:** giant condensed headline with the portrait inside the type, short editorial note top-right, a ticket-shaped CTA bottom-left. After Coframe: the offer became the H1, the hook moved into the note, the ticket got the brand's bright green fill, and the competing "free audit" link left the hero.
- **Time-cost calculator:** the visitor's numbers in, hours out, with the share-handled assumption as its own labelled slider and "illustrative estimate, not a result" beside the result.
- **Comparison table:** "A new hire" vs "An AI employee from [brand]": four rows (process, training, who runs it, know-how), stacked into label pairs on phones.
- **Three-question finder:** one question at a time, result names one offer, what it does, how it runs, and a CTA. Clicks advance; on a keyboard, arrows choose and Enter advances (arrows also change radios, so advancing on every change would skip questions).

## Accessibility floor (WCAG 2.2 AA)

- Body text contrast ≥ 4.5:1, large text ≥ 3:1. On coloured bands, tint secondary text from the foreground, never plain grey.
- Links inside text are underlined (a site-wide `a { text-decoration: none }` fails 1.4.1).
- Every control is keyboard reachable with a visible focus ring; widgets announce results (`aria-live`).
- No horizontal scroll from 320px up. Tap targets ≥ 44px.
- Content sits inside landmarks (header/nav/main/aside/footer).
- `hidden` must actually hide: a CSS `display:grid` on the same element overrides it. Add `[hidden]{display:none!important}` in components that toggle.

## Verify

Look at real renders at 1440, 1280×760, 390 and 320 wide; batch fixes, then look again. Check the CTA position at each size. Rerun `site_check.py` and axe. Test every interactive path by mouse and by keyboard. Only then report it done.
