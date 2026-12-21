---
description: Put a decision to the Democratic Council (four members debate, then vote)
argument-hint: "<decision or proposal>"
---
Run the Democratic Council on this decision: $@

Use the `subagent` tool for every step. Each task must be self-contained, because subagents can't see this conversation.

1. **Frame.** Run `chair-agent` with the decision. Ask for the motion (split into clauses if it mixes facts and values), the context and the decision criteria, with every unverified fact marked as such.
2. **Openings.** In parallel, give the chair's framing to `optimistic-agent`, `skeptic-agent`, `realistic-agent` and `ethicist-agent`. Ask each for an opening position from its own lens, under 250 words.
3. **Rebuttals.** In parallel, give each member all four openings. Ask it to answer the strongest point against its position and to flag anything ethically unresolved.
4. **Vote.** In parallel, give each member the full record. Ask for For, Against or Abstain, a confidence level, and what changed its mind.
5. **Verdict.** Run `chair-agent` with the full record. Ask for the verdict: the tally, the strongest arguments on each side, open risks and next steps.

Show me the verdict first, then a short summary of each round. The council advises; I decide.
