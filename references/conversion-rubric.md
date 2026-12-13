# Conversion rubric

Score each check **pass (1)**, **partial (0.5)** or **fail (0)**, multiply by its weight, and divide by the total weight (40) for a 0–100 Conversion score. Every fail or partial becomes a finding in the report, in the "Today / If we / Test" format from SKILL.md.

Impact: **High** = weight 3–4, **Medium** = 2, **Low** = 1.

| # | Check | Weight | Pass when | Why it matters | Source |
|---|---|---|---|---|---|
| 1 | Headline names the buyer and the result | 4 | In 5 seconds a stranger can say who it's for and what they get. A clever hook can stay, as the subhead. | Visitors decide in seconds whether a page is for them; a hook without an offer makes them work it out. | NN/g (F-pattern, 10-second rule) |
| 2 | One primary action, stated as what happens next | 3 | One main CTA, repeated; its label matches where it goes ("Apply", "Book a call", "Get the guide"). | A vague or mismatched label lowers clicks and breaks trust on the next page. | NN/g (link and button labels) |
| 3 | The primary CTA looks like a button | 3 | Filled, high contrast, clearly the most prominent control in its area. | Ghost or card-like CTAs get read as content and skipped. | NN/g (flat design, clickability signifiers) |
| 4 | CTA above the fold on phones | 3 | Visible without scrolling at 390×844 and 1280×760. | Most first visits are on phones; a CTA several screens down loses the ready-now visitors. | NN/g (scrolling and attention) |
| 5 | No competing action beside the main CTA | 2 | Secondary options (free guide, newsletter) live elsewhere, or are clearly secondary and further down. | Two equal choices at the decision point lower action on both (choice overload). | NN/g; Hick's law |
| 6 | Proof beside the main CTA | 3 | A real, permitted proof point near the CTA: client name, result, rating, credential or "built and used here". | Visitors look for evidence right where they are asked to commit. **Never invent it; if none exists, say so and use a true credential.** | Baymard; NN/g (trust) |
| 7 | Concrete outcomes near the intro | 2 | 3–5 specific, true outcomes ("New inquiries answered and good fits booked"). No numbers you cannot back. | Specific outcomes let visitors picture the change; abstractions don't. | NN/g |
| 8 | The page answers "what does it cost / what happens next" | 2 | Price, a price range, or a clear statement of how pricing works and what the first step costs and takes. Respect a no-public-prices rule: then say how it is scoped. | Hidden cost is a top reason to leave. If prices are private by policy, the next step must still be clear. | Baymard (cost transparency) |
| 9 | The promise in the CTA is delivered on the page | 2 | If the CTA says "Find my…" or "See your…", the page offers a fast way to do that (finder, quiz, calculator, sample). | A promise the page doesn't keep feels like a bait-and-switch. | Coframe finding on upgradewithai.co; NN/g |
| 10 | Alternative to the obvious choice is addressed | 2 | The page names what buyers would otherwise do (hire, DIY, competitor) and shows the trade-off, ideally as a short table. | Buyers compare against their default option, not against nothing. | NN/g (comparison tables) |
| 11 | Personal stakes made visible | 2 | A calculator or self-check turns the problem into the visitor's own number, using their inputs and labelled assumptions. | A personal number motivates more than a generic claim. Must be honest: their inputs, visible assumptions. | Coframe experiment; behavioural research on self-relevance |
| 12 | Who it's for is unmistakable, without excluding good fits | 2 | The buyer is named by situation ("more clients than hours") and the examples are wide enough that adjacent fits don't self-exclude. | Too narrow loses good buyers; too vague converts no one. | Positioning practice (April Dunford) |
| 13 | Scannable structure | 2 | Short sections, each with a heading that says something, ending on a line that leads into the next. | Most visitors scan; headings carry the argument. | NN/g (scanning) |
| 14 | Forms are short and honest | 2 | Only the fields needed now; says what happens after submit and how fast. | Every extra field costs completions. | Baymard (form usability) |
| 15 | Mobile layout holds | 2 | No horizontal scroll at 320px; tap targets ≥ 44px; text ≥ 16px. | Broken mobile layouts read as untrustworthy. | WCAG 2.2 (2.5.8, 1.4.10) |
| 16 | Trust basics | 2 | Real person or team named, contact route, privacy policy, terms. | Missing basics make visitors hesitate before giving details. | Baymard |

## Writing findings

- Quote the page exactly ("Today: …"). Never paraphrase the problem away.
- One finding, one test. A test is a single change a developer could ship and measure.
- Rank by impact, then by how cheap the fix is.
- If a check conflicts with the owner's rules, list it under **Not recommended for you** with the reason.
- Never attach a lift percentage you did not measure on this site.
