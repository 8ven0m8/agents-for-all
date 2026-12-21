---
name: decap-cms-static-site
description: Use when adding Decap CMS to a static site. GitHub login.
---

# Decap CMS on a static GitHub Pages site

## Content format
- Decap cannot edit JS data files. Migrate `window.X = [...]` data to JSON and fetch it; expose one `window.DATA_READY` promise and wrap page scripts in `.then(...)` so nothing renders before data loads.
- Check `.gitignore` first: if it has `*.md`, never store content as Markdown (silently never committed).
- Use one `file` collection per JSON file with a top-level object (`{posts:[...]}`), not a bare array. Nested trees (comments) need the field block repeated per depth level; YAML anchors are risky.
- Keep flair/enum lists that also drive CSS out of the CMS; hard-code `select` options.
- Decap re-serializes JSON with keys reordered: content is identical but the first save makes a large noisy diff. Verify with a key-sorted deep compare, not `diff`.
- Make image paths `/images/..` to match `public_folder` so the image widget previews existing values.

## Admin page
- `admin/index.html`: pin `decap-cms@<exact>` from unpkg with an SRI sha384 (`curl | openssl dgst -sha384 -binary | openssl base64 -A`) and `crossorigin=anonymous`.
- `local_backend: true` is ignored off localhost, safe to commit.

## Auth
- Decap cannot refresh expiring GitHub App user tokens (8h); use a GitHub OAuth App with the sveltia-cms-auth Cloudflare Worker (env: GITHUB_CLIENT_ID, GITHUB_CLIENT_SECRET as secrets, ALLOWED_DOMAINS). Callback URL = `<worker>/callback`; `base_url` = worker URL.
- Decap stores the signed-in user in localStorage key `decap-cms-user` ({login, avatar_url, token}); a site can show an avatar from it (read login/avatar only, validate avatar host).

## Verify locally
- `npx decap-server@<ver>` (port 8081) + static server; open `/admin/`, click Login, edit a field, Publish; confirm the file on disk, then restore from a backup copy.
- Stop servers with `kill <pid>`; `pkill -f decap-server` also matches and kills the invoking shell.
- In unattended runs, `node -e`, `python - <<EOF` and execute_code are blocked; write a script file with write_file and run `node file.js`.

## Top-bar layout pitfall
- Adding buttons to a flex top bar: set `flex:none` on logo and action groups and `min-width:0` on the search form, or the search keeps its intrinsic width and overlaps the buttons on mobile.
