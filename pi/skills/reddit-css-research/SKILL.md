---
name: reddit-css-research
description: "Use when you need Reddit's real CSS values."
---

# Getting real Reddit (shreddit) CSS when reddit.com is blocked

- www.reddit.com 403s/CAPTCHAs (browser too: "Prove your humanity"). Do not try to bypass it.
- `https://web.archive.org/web/2025/https://www.reddit.com/r/<sub>/` returns the full server-rendered page (~500KB). Tailwind is inlined in `<style id="tailwind">`; component CSS links are `.../shreddit/<name>-client-css-<hash>.css`.
- `https://www.redditstatic.com/shreddit/<file>` is directly fetchable once you know the hashed name (read it from the archived page). `styles-css-*.css` is the base sheet.
- Post pages: use CDX (`web.archive.org/cdx/search/cdx?url=reddit.com/r/webdev/comments/&matchType=prefix&filter=statuscode:200&collapse=urlkey&limit=300&fl=timestamp,original,length`), pick one >120KB, fetch `/web/<ts>/<url>`. Some subs 504 or return the "offline" page: try another sub. ALWAYS pipe CDX output through `cut -c1-200`/`head` (error pages embed base64 images).
- Left rail nav, flair, vote/action bar live in lazy partials or shadow DOM: not in archived HTML. Label those values inferred.
- Sandbox quirks: heredocs and `python3 -c` are blocked in unattended runs; write a script with write_file and run `python3 file.py`. Regex over 1MB HTML with nested quantifiers hangs: split on `}` with `tr '}' '\n'` and grep instead.

## Confirmed values (Reddit CSS, Jan 2026 / Feb 2025 captures)
- Scale (size/line-height): text-12 .75/1rem, 14 .875/1.25, 16 1/1.25, 18 1.125/1.5, 20 1.25/1.25, 24 1.5/1.75, 32 2/2.25. `xs` breakpoint = 768px. Weights: font-semibold 600, font-bold 700.
- Buttons (theme-beta): md/lg 600 14/20, sm 600 12/16. Feed title: semibold text-16 <768, text-18 >=768. Post page h1: semibold 18 <768, 24 >=768. Community h1: bold 18 <768, 32 >=768. Feed/post/comment meta: text-12, names font-bold. Post/comment body `.md text-14`. Right-rail section h2: uppercase text-12 semibold, no tracking; links text-14; community details text-[12px]. Comment Reply button: text-12 button-plain-weak.
- Reddit's own font stack is the system stack (-apple-system, BlinkMacSystemFont, Segoe UI, Roboto...), not Reddit Sans.
