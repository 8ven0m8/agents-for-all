# Specialist Routing

## The Routing Rule

Given the same set of specialists, ordering them differently produces completely different outcomes.

## Routing Patterns

| Pattern | Order | Use When |
|---------|-------|----------|
| **Investigate → Decide** | Researcher → Data Architect → Product Manager | The question needs evidence gathering before decision-making |
| **Design → Build** | Technical Architect → Implementation Planner | Architecture must be defined before work can be sequenced |
| **Create → Polish** | Writer → Editor → Copy Editor → Verifier | Content pipeline with progressive refinement |
| **UI: Design → Build → Design QA** | (UX Designer ∥ Brand Designer) → Frontend Engineer → (UX Designer ∥ Brand Designer ∥ Verifier) | Any page/app the user will look at. Spec owners review their own spec; verdict PASS/CHANGES with element-level fixes; conflicts: UX wins structure, brand wins look |
| **Explore → Converge** | Multiple specialists in parallel → Orchestrator synthesis | The question benefits from diverse simultaneous perspectives |

## UI Brief Essentials

- Name the anti-patterns to eliminate explicitly in both design cards (the generic-AI-site list in SKILL.md); designers should output a decisive spec, not option menus.
- Brand designer: one direction, ≤1 accent colour, type scale, AA contrast ratios, a generated avatar/identity mark instead of emoji, radii set, focus rings that follow control shape, ≥44px tap targets, motion + reduced-motion, a don't-list.
- UX designer: consider non-card layouts (directory/list + detail panel, editorial index); define at-rest vs detail fields; no mid-sentence truncation; ASCII wireframes at 375/1440.
- Content fields stay verbatim; design decides which fields appear where.
- One selection language per page. The selected filter/tab and the selected list item use the same treatment (e.g. wash + leading bar, underline on tabs). A heavy inverted fill on the filter beside a quiet row highlight reads as two systems and outweighs the H1. Settle it in the rulings comment before the build.
- When a reviewer's finding contradicts one of your own rulings, wait for the other spec owner's review before reversing it, then reverse it explicitly in the fix-round rulings table.

## First-build pixel checklist (paste into the build card)

First redesign builds pass functional QA but fail design QA on these. Listing them up front saves a fix round:
- Selected, hover and focus bands share the exact left/right edges of the row hairlines. No negative-margin bleed (`margin-inline:-Npx; width:calc(100%+2N)`).
- Identifiers (`@handles`) are `white-space:nowrap` on their own line. Never break them mid-word at hyphens, and drop `·` separators that strand at line ends.
- Monogram/avatar text is ≥12px with ≥3px clearance in the smallest tile. Cap monograms at 3 letters and size tiles from the longest one.
- Counts in a filter list share one right edge: a grid column with `tabular-nums`, labels allowed to wrap.
- A sticky section heading needs a bottom hairline or background gap, so content scrolling under it isn't cut off at the top edge.
- Lock page scroll while a dialog/sheet is open, and make the scrollable body a focusable region so the keyboard scrolls it.
- A sticky side pane must not overlap the footer when the list is short: give the body a `min-block-size`, never a negative-margin hack.
- The key section of a detail pane (e.g. links to related items) is visible at 1440×900 without scrolling. Tighten spacing on the scale; don't shrink the prose size.
- Search results show why they matched when the match isn't in a visible field (a snippet with `<mark>`).
- Only values from the spacing scale are used. Sticky offsets are named tokens, not bare numbers.

## Routing Decisions

For each sub-task:
1. Which profile has the right methodology?
2. Is this profile available or blocked?
3. What does this profile need from previous profiles?
4. What will the next profile need from this one?
