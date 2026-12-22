"""Script-free editions of the Claude plugins for Anthropic's plugin directory.

The directory only takes scripts from Verified organizations, so claude/directory/<team>/ is a copy of
claude/plugins/<team>/ without scripts, with the skill text rewritten so Claude does those steps itself.
The full plugins, scripts included, stay in claude/plugins/ for our own marketplace.
Every edit must match: if a skill's text changes, the build stops here instead of shipping stale instructions.
"""
import json, re, shutil

ALLOWED = {".md", ".txt", ".json", ".yaml", ".yml", ".png", ".jpg", ".jpeg", ".gif", ".webp"}
IMAGES = {".png", ".jpg", ".jpeg", ".gif", ".webp"}
BAD_NAMES = {"claude.md", "claude.local.md", "agents.md", "requirements.txt", "package.json", "package-lock.json",
             "pnpm-workspace.yaml", "compose.yaml", "compose.yml", "docker-compose.yml", "taskfile.yml", "cmakelists.txt"}
CREDENTIAL = re.compile(r"\b[A-Z][A-Z0-9]*_(?:[A-Z0-9_]*_)?(?:KEY|TOKEN|SECRET|PASSWORD)\b")

EDITIONS = {
    "design": {
        "displayName": "Agents for All: Design",
        "readme": """# Agents for All: Design

Two design specialists for Claude, with the working methods they use.

## Agents

- **ux-designer** maps user journeys, designs interaction flows, applies accessibility standards and checks usability.
- **brand-designer** documents a brand: strategy, visual identity, voice, application rules, governance and an asset inventory.

## Skills

- **ux-methodology**: user research, interaction design, accessibility and usability evaluation.
- **brand-designer**: seven brand templates, with guidance for checking and assembling them.
- **prototype**: throwaway prototypes that answer one design question.
- **artifact-pyramids**: output in layers, from a one-page summary down to the sources.
- **grill-me** and **grilling**: an interview that stress-tests a plan before you build it.
- **handoff-doc**: a summary that lets a new session continue the work.

## Try it

- "Ask the UX designer to review this signup flow for accessibility."
- "Have the brand designer write a brand card for my project."

## What it runs and sends

This plugin contains only Markdown instructions. It has no scripts, hooks or MCP servers, needs no API keys, and does not collect or send data itself. Claude does the work with the tools and permissions you already gave it.

## More

This is one team from [Agents for All](https://agents.pranjalsapkota.com.np), an independent open-source project. Source and issues: [github.com/8ven0m8/agents-for-all](https://github.com/8ven0m8/agents-for-all). Licensed under MIT; third-party sources are credited in the repository's NOTICE.md.
""",
        "remove": ["skills/artifact-pyramids/scripts", "skills/artifact-pyramids/README.md", "skills/brand-designer/scripts"],
        "gone": ["brand-book compile", "brand-book validate", "brand-book init", "`generate ", "`generate`", "scripts/",
                 "extract-atoms", "pyramid-status"],
        "edits": {
            "skills/artifact-pyramids/SKILL.md": [
                (r"## Scripts\n.*?(?=## Templates\n)", """## Audits and extraction

- **Audit a project's structure:** list the project's files and check that each layer exists: one summary in `01-summary/`, one file per dimension in `02-analysis/`, and sources in `03-dossiers/`. Check that every file ends with a `SOURCES` section whose paths exist. Report each layer as present, incomplete or missing.
- **Extract claims from a source:** read the source and list its atomic claims, one checkable statement each, with the passage that supports it. Leave out opinion and repetition.

"""),
                (r"## Quick Start\n.*?(?=## Project Structure\n)", """## Quick Start

1. Create the three layer folders shown below in the project.
2. Read the Project Scaffold template and write a filled-in copy as the project's `00-index.md`.
3. Collect sources in `03-dossiers/`, analyse them in `02-analysis/`, then write the summary.
4. Audit the structure as described above.

"""),
            ],
            "skills/brand-designer/SKILL.md": [
                (r"compatibility: >-\n.*?(?=metadata:\n)", "compatibility: All templates are plain markdown. Works with any agent supporting Agent Skills.\n"),
                (r"## Quick Start\n.*?(?=## When to Use This Skill\n)", """## Quick Start

1. Create a folder for the brand and write a copy of each template you need into it.
2. Fill in the templates, starting with strategy, then visual identity, then voice.
3. Validate each file with the checklist in step 3 below.
4. Assemble the brand card or the full brand book.
5. Optionally, write an image prompt for the brand card.

"""),
                (r"### 3\. Validate\n.*?(?=## Reference Files\n)", """### 3. Validate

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

"""),
                (r"The `generate swatch` command provides hex values in the prompt", "A swatch prompt includes the hex values"),
                (r"The `generate` script constructs prompts regardless of backend\.", "The prompts work with any image generator."),
                (r"The prompts work without this; they just improve with it\.", "Reference images are optional; they just improve the result."),
                (r"This means: compile may show placeholder text", "This means: the assembled card may show placeholder text"),
                (r"- `nous-branding`[^\n]*\n- `cli-builder`[^\n]*\n", ""),
            ],
            "skills/brand-designer/references/artifact-hierarchy.md": [
                (r"\(b\) Generated image via `scripts/generate brand-card`", "(b) Image made from a brand card prompt"),
                (r"`generate brand-card --layout portrait\|landscape` — renders", "Portrait or landscape brand card: shows"),
                (r"`generate swatch` \(palette visualization\), `generate logo-bg` \(logo on different backgrounds\), `generate mockup` \(application examples\)", "Color swatch (palette visualization), logo background (logo on different backgrounds), mockup (application examples)"),
                (r"`generate moodboard \[--theme <name>\]` — visual mood board", "Mood board, optionally themed: visual mood board"),
                (r"`generate mockup --type stationery\|social\|signage\|digital`", "Mockups: stationery, social, signage, digital"),
                (r"Compiled markdown via `brand-book compile --artifact full`", "All specs assembled into one markdown document"),
                (r"## Production Flow\n.*?(?=## Who Needs What\n)", """## Production Flow

1. **Fill** the templates with the brand's information.
2. **Validate** required fields, color spaces and cross-references.
3. **Brand card:** assemble the markdown one-pager, then optionally write a prompt for the image version.
4. **Brand book:** assemble all specs into one markdown or HTML document.

"""),
            ],
            "skills/brand-designer/references/image-generation.md": [
                (r"using the `generate` script and reference-image-aware prompts\. Follows patterns proven in nous-branding and groktopus-branding\.", "with brand-aware prompts and reference images."),
                (r"The built-in `image_generate` tool cannot.*?reference-image-capable backend\.", "Build every prompt from the brand's documented data, not from memory. If the image tool accepts reference images, add the logo and existing brand material; if not, the prompt has to carry the brand on its own."),
                (r"## Subcommand Prompt Guide", "## Prompt Guide by Image Type"),
                (r"### `generate brand-card`", "### Brand card"),
                (r"### `generate mockup --type signage`", "### Signage mockup"),
                (r"### `generate swatch`", "### Color swatch"),
                (r"### `generate moodboard`", "### Mood board"),
                (r"## LLM Enhancement\n.*\Z", """## Check the Result

Before handing over a prompt or an image:
- Refine the prompt against the brand voice
- Compare the output with the documented colors, typography and usage rules
- Say plainly whether it is on-brand, and what is off
"""),
            ],
            "skills/brand-designer/references/brand-card-formats.md": [
                (r"### 5\. CLI-Generated / Markdown \+ Compiler", "### 5. Markdown Brand Book"),
                (r"Medium — markdown \+ CLI", "Low — plain markdown"),
                (r"Low — use the `generate` script", "Low — write a prompt and use an image generator"),
                (r"CLI-generated markdown \+ design tokens", "Markdown brand book + design tokens"),
            ],
            "skills/brand-designer/templates/brand-card.md": [
                (r"When complete, run `generate brand-card`\n  to produce the image version\.", "When complete, use it to\n  write a prompt for the image version."),
            ],
        },
    },
}


def check(root, gone):
    """Mirror the directory's file rules we can test locally. Returns a list of problems."""
    bad, size = [], 0
    files = [f for f in root.rglob("*") if f.is_file()]
    for f in files:
        rel = f.relative_to(root).as_posix()
        if f.name != "LICENSE" and f.suffix.lower() not in ALLOWED:
            bad.append(f"{rel}: file type not allowed")
        if f.name.lower() in BAD_NAMES:
            bad.append(f"{rel}: file name not allowed")
        if f.suffix.lower() in IMAGES:
            continue
        raw = f.read_bytes(); size += len(raw)
        text = raw.decode("utf-8")
        if text.startswith("#!") or "\0" in text:
            bad.append(f"{rel}: looks like a program")
        bad += [f"{rel}: still mentions {g!r}" for g in gone if g in text]
        bad += [f"{rel}: credential variable {m.group(0)}" for m in CREDENTIAL.finditer(text)]
        names = [x.name for x in files]
        for block in re.findall(r"```(?:bash|sh|shell|console)\n(.*?)```", text, re.S):
            bad += [f"{rel}: a shell command names {n}" for n in names if n in block]
    if size > 500 * 1024:
        bad.append(f"{size // 1024} KiB of text; the limit is 500 KiB")
    return bad


def build(repo):
    out = repo / "claude" / "directory"
    problems = []
    for team, ed in EDITIONS.items():
        dst = out / team
        shutil.copytree(repo / "claude" / "plugins" / team, dst)
        for r in ed["remove"]:
            p = dst / r
            shutil.rmtree(p) if p.is_dir() else p.unlink()
        for rel, edits in ed["edits"].items():
            f = dst / rel
            text = f.read_text()
            for pat, new in edits:
                text, n = re.subn(pat, lambda m: new, text, flags=re.S)
                if n != 1:
                    problems.append(f"{team}/{rel}: edit matched {n} times: {pat[:60]!r}")
            f.write_text(text)
        mf = dst / ".claude-plugin" / "plugin.json"
        m = json.loads(mf.read_text())
        mf.write_text(json.dumps({"name": f"agents-for-all-{team}", "displayName": ed["displayName"],
                                  **{k: v for k, v in m.items() if k != "name"}}, indent=2) + "\n")
        (dst / "README.md").write_text(ed["readme"])
        shutil.copy2(repo / "LICENSE", dst / "LICENSE")
        problems += [f"{team}/{p}" for p in check(dst, ed["gone"])]
    return problems
