# Third-party notices

This project bundles work from other open-source projects. Their licenses still apply to the parts listed here.

| Component | Where it appears | Source | License |
|---|---|---|---|
| Agent personas and 56 methodology skills (artifact-pyramids, executive-methodology, backend-engineering, …) | every agent | [magnus919/hermes-profiles](https://github.com/magnus919/hermes-profiles) | MIT, Copyright (c) 2026 Magnus Hedemark |
| 24 engineering and productivity skills (grill-me, tdd, code-review, to-spec, implement, …) | engineering, planning and other teams | [mattpocock/skills](https://github.com/mattpocock/skills) | MIT, Copyright (c) Matt Pocock |
| `subagent` tool for Pi (`pi/extensions/subagent/`) | Pi package | [earendil-works/pi](https://github.com/earendil-works/pi) (`examples/extensions/subagent`) | MIT, Copyright (c) 2026 Earendil Inc. (full text in `pi/extensions/subagent/LICENSE`) |

Changes made here: personas and skills were adapted while the agents were in use, renamed where they clashed with built-in commands (`handoff` → `handoff-doc`), translated from Hermes-specific tool names to platform-neutral wording for non-Hermes platforms, and repackaged into each platform's format. The Pi subagent tool was changed to load the bundled agents and list them in its description.

Not bundled (install them from their own sources if you want them): Figma's agent skills (`figma/mcp-server-guide`) and the Remotion video skills.

## Artwork on the docs site

The Agents for All mascot (`docs/mascot.svg`, `docs/favicon.svg`) is original to this project and covered by its MIT license.

Platform artwork is used only to show which tools the agents work with. Each one stays the property of its owner, and Agents for All is not affiliated with or endorsed by any of them.

| Artwork | File | Source | License or terms |
|---|---|---|---|
| Hermes Agent mascot | `docs/platforms/hermes-*.svg` | [NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent) `assets/nous-girl-*.svg` | MIT, Copyright (c) 2025 Nous Research |
| OpenClaw mascot | `docs/platforms/openclaw.svg` | [openclaw/carapace brand kit](https://github.com/openclaw/carapace/tree/main/brand-kit) | MIT, Copyright (c) 2026 openclaw |
| Pi logo | `docs/platforms/pi.svg` | [pi.dev/logo-auto.svg](https://pi.dev/logo-auto.svg) | Pi project logo, used unmodified |
| Paperclip lockup and agent character | `docs/platforms/paperclip-*` | [Paperclip creator kit](https://paperclip.ing/creators/kit/) | Used per the kit's rules: logo unmodified, character shown as an agent |
| elizaOS logo | `docs/platforms/elizaos.svg` | [elizaOS/eliza](https://github.com/elizaOS/eliza) `packages/app/public/brand/logos/logo_blue_nobg.svg` | MIT, elizaOS |

| Clawd (Claude Code) | `docs/platforms/claude-code.svg` | Pixel art shipped inside Claude Code | Anthropic. Not published for reuse; used without permission |
| Claude logo (Cowork) | `docs/platforms/claude.svg` | claude.com | Anthropic. Not published for reuse; used without permission |
| OpenAI dots characters (Codex) | `docs/platforms/codex-dots-*.webp` | openai.com/dots | OpenAI. Not published for reuse; used without permission |
| Grok Bot face | `docs/platforms/grok-bot.svg` | grok.com | xAI. Not published for reuse; used without permission |

The owners of the last four can ask for their artwork to be removed and it will be taken down promptly.
