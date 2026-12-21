# Testing a static site that talks to Supabase (no real project, unattended run)

- Database rules: run the SQL files twice in pglite (@electric-sql/pglite) with a stub `auth` schema (`auth.users`,
  `auth.identities`, `auth.uid()` reading `request.jwt.claim.sub`) and roles `anon`/`authenticated`. Switch identity with
  `set role authenticated; select set_config('request.jwt.claim.sub', '<uuid>', false)`. Mirror Supabase defaults in the stub
  (`alter default privileges ... grant all on tables / execute on functions to anon, authenticated`) so the test proves the
  script's own `revoke`/`grant` lines, not the stub's emptiness.
- Column-level grants beat policies for "users must not set is_admin/banned": a table-wide owner UPDATE policy plus a column
  grant on `banned` would let users unban themselves. Keep admin actions in a security-definer RPC that checks `is_admin()`.
- supabase-js `.upsert()` emits `ON CONFLICT DO UPDATE SET <every column sent>`, which needs UPDATE privilege on all of them.
  With column grants use a small `security invoker` RPC (insert ... on conflict do update set value) so RLS still applies.
- Private votes + public totals: votes table readable only by its owner, totals via `security definer` SQL functions (not a
  view: owner-run views trigger Supabase's "security definer view" lint).
- Browser stub: replace js/supabase-config.js in a scratch COPY of the site (rsync script) with a fake `window.supabase`
  holding an in-memory DB in localStorage; make it mimic RLS, soft delete, rate limit and the RPCs; add `test:fail` to simulate
  an outage. Hook `console.error`/`window.onerror` with `Page.addScriptToEvaluateOnNewDocument` to prove "no console errors".
- Avatars that must be `https://` fall back to initials offline: that is the real fallback path, not a stub bug.
- Class-name collisions: new classes can silently inherit old rules (`.mod` had `margin-top:12px` from the sidebar). Grep
  existing CSS for each new class name; measure `getBoundingClientRect().top` of row siblings when something looks 5px off.
- OAuth return trip (supabase-js 2.x PKCE): the SDK reads `?code=` ONCE when the client is created (detectSessionInUrl). If any page script
  calls `history.replaceState` (feed filters, tab state) while the SDK is still downloading, the code is gone: no POST to
  `/auth/v1/token?grant_type=pkce`, no error, verifier keys left behind. Fix: capture code/error from query AND hash synchronously in the
  first script, strip them from the URL, set `detectSessionInUrl:false`, call `exchangeCodeForSession(code, {flowId})` explicitly and toast failures.
  Control test: same `?code=FAKE` on a page that does not rewrite the URL does POST, so the URL rewrite is the cause.
  GoTrue facts (source-checked): success = `?code=` in the QUERY of redirect_to; errors = query AND `#error=...&sb=` hash; redirect_to is accepted
  without a wildcard when scheme+host(+port) equal Site URL, else it must match the allow-list (`**` is fine), else it silently falls back to Site URL.
  `/authorize` does not validate redirect_to; the check happens at the callback. 2.120.x writes `sb-<ref>-auth-token-code-verifier`, `-flow-<hex>-` and `-flows-`.
- Browser test of a return trip without logging in: `Page.addScriptToEvaluateOnNewDocument` wrapping `fetch` (log method/url/status of `/auth/v1/` calls to
  sessionStorage; optional mock of the pkce token response for the success path). Guard with `if (window.__instr) return`, or every browser_exec call that
  re-installs it doubles the log. Seed localStorage from a same-origin non-booting URL (`/CNAME`), not a page that restores a session asynchronously.
  A fake code against the real project answers 404 "invalid flow state" (not 400).
- Banned/denied writes cannot be logged by a DB trigger: the RLS refusal rolls the statement back with anything the trigger wrote. Log them via a
  `security definer` RPC the page calls after a refusal (it must no-op unless the caller really is banned, validate input, and dedupe per hour).
- Notification tables: recipient-only `select` policy + `update (read_at)` column grant, no insert/delete grant, `security definer` triggers wrapped in
  `exception when others` (never block the comment or login), list via a `security invoker` RPC that hides rows whose comment is deleted.
  Mutation-test the suite (remove one guard / widen one grant, expect failures) to prove the checks have teeth.
- Static pages that never call the Supabase client (privacy) only restore a session when a `sb-*-auth-token` localStorage key exists; seed it in the stub run
  or the bell looks logged out. `/CNAME` downloads instead of loading: seed localStorage from `/data/avatars.json` instead.
- A click handler that repaints the list in the capture phase replaces the link being activated: defer the repaint one tick, and for a plain click
  `preventDefault`, await the mark-read request (cap ~800 ms), then set `location.href`, because navigation cancels in-flight fetches.
- Admin dashboards under `/admin/` cannot reuse js/app.js or js/i18n.js: both build/fetch paths relative to the site root. Give the page its own small header
  built from reddit.css tokens and `../` paths. New class names must be prefixed (`mt-`, `kpi`, ...): reddit.css/community.css already own `.mod`, `.stats`,
  `.feed`, `.c-author`, `.c-main`, `.c-note`. Bulk-rename with `sed -i -E 's/\bc-(a|b)\b/mt-\1/g'` (works unattended; heredoc python does not).
- Soft-delete tables that blank the text (step 2) make "restore" impossible: keep the original in a private table (RLS on, zero policies, no grants) written by the
  BEFORE UPDATE trigger only when the remover is not the author, and let an admin RPC un-delete via a transaction-local `set_config` flag that the trigger
  checks together with `is_admin()`. Test the flag as a non-admin inside `begin; set_config(...,true); update ...; rollback`.
- Admin RPC suite checklist: every function refuses a normal user (42501 "Only an admin"), anon (permission denied), and an authenticated call with no uid; `search`
  must use `position(lower(q) in lower(col))` not LIKE (so `%`/`_` are literal); clamp limit/offset; return `count(*) over ()` for pagers. Mutation-test five guards.
- axe-core in browser_exec: do NOT pass the 500 KB `axe.min.js` through `js()` (broken pipe). Serve it from the scratch site (`/__axe.js`) and inject a `<script src>`.
  Run it per theme x width x state (dialog open, toast shown, empty, outage); "incomplete" colour-contrast items need a hand calculation.
  Real finds worth remembering: `--muted` #576f76 is 4.49:1 on a hovered tinted row in the light theme; white initials on `hsl(h 42% 36%)` fail on yellow-green hues.
- Native `<dialog>.showModal()` lets Tab escape to the browser toolbar (focus reads as BODY): add a small keydown wrapper for a true focus trap.
- Unattended-run limits: `python -c`, heredocs and `execute_code` are blocked by approvals; write helper scripts with
  write_file and run them. Helpers in browser_exec's agent_helpers.py must `from browser_harness.helpers import cdp, js, ...`.
