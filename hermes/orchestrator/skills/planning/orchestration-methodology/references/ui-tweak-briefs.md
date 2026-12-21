# UI tweak briefs: assets, titles and images

Depth for the "Small tweaks after a build" rule in SKILL.md. Load when a tweak card involves a user-supplied image, a favicon, a banner or the page title.

- **Text-on-solid banner images** (a screenshot of code or a wordmark): tell the worker to crop the screenshot's frame lines. Then use `background-size: contain`, centred, on a background colour sampled from the image. `cover` clips the text at narrow or very wide widths.
- **User-supplied images** arrive at an orchestrator cache path. Give the worker that absolute path, describe the image in one line so it can tell which file is meant, and tell it to copy the image into the repo under a stable name (e.g. images/avatar.png). The site must never reference the cache path, because the cache is pruned.
- **An image already in the repo** ("use redditlogo.webp"): search for it, then vision-check it before writing the card. Icons and logos often have a solid white background and wide margins, which show as a white square holding a tiny logo in a 16px dark tab. Tell the worker to make a trimmed copy with a transparent background and generate the favicon PNG, ICO and apple-touch sizes from it, leaving the original untouched.
- **"Page title"** means the browser tab `<title>` (and any JS that sets document.title on that page) only. On a subreddit-style site the home tab reads the bare name with no "r/", while on-page labels keep r/. List the surfaces that must NOT change in the card.

## Renames and identity pairing (persona sites)

- **Scope a rename to exactly the string the user named, with its prefix** ("u/X", not "X in any form"). One name often plays two roles: the community/site name (r/X, header, tab title, About box, Welcome title, footer) and the user handle (bylines, comments, OP, mods list). Before routing, grep the name, sort the hits by role, and put a KEEP list in the card alongside the CHANGE list. If a hit's role is unclear, ask in the kickoff reply. An over-broad brief renames the community too, and the user has to come back and correct it.
- **Each identity has its own image** (e.g. community icon = face photo, user avatar = mascot or GitHub picture). Put a label→image pairing table in every card that touches names or avatars ("r/X always with image A; u/Y always with image B; never crossed") and list the render sites by role. On a subreddit-style home feed the card header shows the POSTER (u/ + user avatar), not the community. Workers re-key avatar helpers during renames and silently cross the pairs.
- **Vision-check every label+image pair before saying it's right** (feed card headers, post byline, community chip, comments, mods list). Don't present a worker's unrequested pairing change as a nice addition; check it against the identity model first. Reporting a crossed pair as correct costs a correction round and the user's trust.

## Menus and follow-up fixes

- **Moving items between menus:** list each item with its visibility condition per state in the card (e.g. "Site admin: logged-in owner only; never in the logged-out menu"). Workers carry items over as-is, and an owner-only link ends up in every visitor's menu. Vision-check the logged-out menu screenshot for owner-only items before reporting.
- **A defect in files a queued card will edit:** put the fix in a kanban_comment on that gated, not-yet-started card instead of creating a parallel card. Workers read the comment thread when they start. Confirm its handoff mentions the fix.
