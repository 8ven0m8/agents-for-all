---
name: brand-designer
description: >-
  Create comprehensive brand identity documentation for any brand. Guides you
  through documenting strategy, visual identity (logo, color, typography, imagery),
  voice and tone, application guidelines, governance, and asset inventory.
  Produces markdown specs, compiled brand books, and brand-compliant images via
  reference-image-aware generation. Use when you need to capture a brand's identity
  in structured, durable form — for vault storage, agency handoff, or press kit
  distribution.
license: MIT
compatibility: All templates are plain markdown. Works with any agent supporting Agent Skills.
metadata:
  source: "https://github.com/agentskills/agent-skills"
  spec-version: "1.0"
  category: creative
---

# Brand Designer

A systematic toolkit for documenting brand identity. Elicits brand information through structured templates, validates completeness, compiles into reference documents, and generates brand-compliant images.

## Quick Start

1. Create a folder for the brand and write a copy of each template you need into it.
2. Fill in the templates, starting with strategy, then visual identity, then voice.
3. Validate each file with the checklist in step 3 below.
4. Assemble the brand card or the full brand book.
5. Optionally, write an image prompt for the brand card.

## When to Use This Skill

| Trigger | Artifact | Audience |
|---------|----------|----------|
| "I need a brand card for press/stakeholders" | Brand card (image + one-pager) | Executives, press, partners |
| "I need to document my brand strategy" | Strategy memo | Leadership, marketing |
| "I need visual identity documentation" | Visual identity spec | Designers, developers |
| "I need brand voice guidelines" | Voice & messaging spec | Writers, content team |
| "I need a full brand book for agency handoff" | Compiled brand book | Agencies, partners |
| "I need to inventory all my brand assets" | Asset inventory | Everyone |

## Workflow

### 1. Choose artifact type

The decision tree in `references/canonical-components.md` maps brand maturity to artifact scope:

- **Startup** (<10 people) → Brand card + Strategy memo (condensed)
- **Growing** (10-50) → Full visual identity + voice specs
- **Scaling** (50-200) → All specs + governance framework
- **Enterprise** (200+) → Full system + asset inventory + compiled brand book

### 2. Fill templates

7 templates live in `templates/`. Start with strategy (it informs everything else), then visual-id, voice, and the rest:

| Template | What It Captures | Depends On |
|----------|-----------------|------------|
| `strategy.md` | Positioning, personality, mission, audience | — |
| `visual-id.md` | Logo system, color palette, typography, iconography, imagery | Strategy |
| `voice.md` | Voice attributes, tone matrix, vocabulary, copy examples | Strategy |
| `application.md` | Digital, print, social, co-branding rules | Visual identity |
| `governance.md` | Versioning, review cadence, exceptions | — |
| `asset-inventory.md` | Structured file index | All others |
| `brand-card.md` | Condensed visual summary (sources from others) | Strategy, visual-id, voice |

**Filling technique:** Replace `{{placeholders}}` in each template with your brand's information. Required fields are marked in frontmatter. Optional fields can be removed.

### 3. Validate

Read each filled-in file and check for:
- Missing required fields (see `references/template-schemas.md`)
- Leftover `{{placeholders}}`
- Incomplete color values (missing RGB, CMYK, or Pantone)
- Cross-reference breaks (a brand card that draws on specs that don't exist)

List every problem with its file and field, and fix them before assembling anything.

### 4. Assemble

- **Brand card:** one page drawn from the strategy, visual identity and voice files.
- **Full brand book:** all finished files in one document, in this order: strategy, visual identity, voice, application, governance, asset inventory. Add a table of contents and keep the wording unchanged.

Write markdown by default, or HTML if the user asks for it. See `references/artifact-hierarchy.md` for the complete taxonomy.

### 5. Write image prompts (optional)

Write prompts for a brand card, mockup, color swatch, mood board or logo background from the brand's own data, following `references/image-generation.md`. If an image generation tool is available, offer to use it. Otherwise give the user the prompt. For accurate logos, suggest adding reference images.

## Reference Files

| File | What It Contains |
|------|-----------------|
| `references/canonical-components.md` | Definitive component hierarchy + maturity decision tree |
| `references/artifact-hierarchy.md` | Every artifact: who consumes it, format, depth, relationships |
| `references/gold-standard-analysis.md` | Structural analysis of Cash App, IBM, Netflix, Bang & Olufsen, Klarna |
| `references/brand-card-formats.md` | Format comparison: PDF vs online vs CLI vs Figma vs image |
| `references/template-schemas.md` | Complete YAML frontmatter schemas for all 7 templates |
| `references/image-generation.md` | Brand-compliant image prompt patterns and reference-image usage |

## Artifact Tiers Summary

```
Tier 0: Brand Card          → image + one-pager        → stakeholders, press
Tier 1: Strategy Memo       → narrative document       → leadership, marketing
Tier 2: Visual Identity     → structured spec          → designers, developers
Tier 3: Voice & Messaging   → guidelines with examples → writers, content
Tier 4: Application         → channel-by-channel rules → producers, agencies
Tier 5: Governance          → framework document       → brand owners, legal
Tier 6: Asset Inventory     → indexed table            → everyone
       └── Compiled Brand Book (Tiers 0-6 combined)    → agencies, partners
```

## Gotchas

### Templates are elicitation tools, not final designs
The templates produce markdown documentation, not designed PDFs. The content is structured and correct; visual polish is a post-processing step. If you need a beautifully designed PDF, export the markdown and lay it out in InDesign/Figma.

### Color accuracy in generated images
Generated images will *approximate* brand colors, not match them precisely. A swatch prompt includes the hex values, but image models interpret color imprecisely. For Pantone-accurate color reference, use the documented values in the spec, not generated images.

### Reference-image-aware generation is setup-dependent
The prompts work with any image generator. To use reference images (logos, existing materials) for better results, you need a generation setup that supports image inputs — e.g., ComfyUI, local Stable Diffusion with img2img, or an API that accepts image references. Reference images are optional; they just improve the result.

### Brand card sources from other templates
The brand-card template uses `source:` frontmatter links to strategy, visual-id, and voice templates. This means: the assembled card may show placeholder text if those source templates aren't filled yet. Fill strategy + visual-id before expecting a complete brand card.

### The skill produces documents, not art
The image generation capability exists, but the primary output is **structured documentation** — markdown that can live in a vault, be versioned in git, and be compiled into various formats. The images are the garnish, not the meal.

## See Also

- `references/image-generation.md` — Detailed prompt craft guide
