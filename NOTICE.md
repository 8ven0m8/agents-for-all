# Third-party notices

This project bundles work from other open-source projects. Their licenses still apply to the parts listed here.

| Component | Where it appears | Source | License |
|---|---|---|---|
| Agent personas and 56 methodology skills (artifact-pyramids, executive-methodology, backend-engineering, …) | every agent | [magnus919/hermes-profiles](https://github.com/magnus919/hermes-profiles) | MIT, Copyright (c) 2026 Magnus Hedemark |
| 24 engineering and productivity skills (grill-me, tdd, code-review, to-spec, implement, …) | engineering, planning and other teams | [mattpocock/skills](https://github.com/mattpocock/skills) | MIT, Copyright (c) Matt Pocock |
| `subagent` tool for Pi (`pi/extensions/subagent/`) | Pi package | [earendil-works/pi](https://github.com/earendil-works/pi) (`examples/extensions/subagent`) | MIT, Copyright (c) 2026 Earendil Inc. (full text in `pi/extensions/subagent/LICENSE`) |

Changes made here: personas and skills were adapted while the agents were in use, renamed where they clashed with built-in commands (`handoff` → `handoff-doc`), translated from Hermes-specific tool names to platform-neutral wording for non-Hermes platforms, and repackaged into each platform's format. The Pi subagent tool was changed to load the bundled agents and list them in its description.

Not bundled (install them from their own sources if you want them): Figma's agent skills (`figma/mcp-server-guide`) and the Remotion video skills.
