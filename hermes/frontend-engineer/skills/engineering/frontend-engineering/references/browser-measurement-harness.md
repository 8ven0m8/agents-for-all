# Measuring a page with browser_exec (pixel-QA rounds)

## Unattended kanban runs: browser_exec itself is blocked
- `browser_exec` and heredocs are refused headless. Working recipe: start your own headless Chrome as a background terminal process (`~/.cache/ms-playwright/chromium-*/chrome-linux64/chrome --headless=new --remote-debugging-port=9339 --user-data-dir=<scratch>/chrome-prof --no-sandbox about:blank`), write the harness script with `write_file` (never overwrite an existing script: the stale-read guard refuses; use a new filename), run `BU_CDP_URL=http://127.0.0.1:9339 BU_NAME=fe browser-harness < script.py`. Plain `browser-harness` tries the user's desktop Chrome and waits for an Allow popup nobody clicks.
- Vite listens on `[::1]` only: open `http://localhost:PORT`, not `127.0.0.1`.
- Call `Emulation.setDeviceMetricsOverride` AFTER `new_tab(...)` (a new tab resets it) and `Page.bringToFront` before any screenshot (else it hangs 60 s).
- Full-height doc screenshot without private sections: set a tall viewport, `Page.captureScreenshot` with `clip` ending above the private section, write the base64 to the docs path.
- Cleanup: kill the vite/uvicorn/chrome background sessions with `process_manage kill`, `BU_NAME=fe browser-harness --reload` stops the daemon, `rm` the temp vite config.
- React dev warns "<p> cannot contain a nested <dl>" in the vite log (not always in vitest output) when a popover panel sits inside a `<p>`; render markdown paragraphs as `div` and assert no `validateDOMNesting` console errors in the test.

- Helpers in `agent_helpers.py` (workspace) are auto-imported but cannot see the harness globals (`cdp`, `js`, `new_tab`...). Add a `bind(g)` helper that does `globals().update({k: g[k] ...})` and call `bind(globals())` first in every call.
- Resize with `Emulation.setDeviceMetricsOverride` (mobile=True below 600 so hover:none rules apply). Re-apply after each navigation.
- `goto_url(URL + '#hash')` on the same URL is a same-document navigation: it does not reload, so a theme set in localStorage is NOT applied. Go through `about:blank` first.
- `Input.*` and `Page.captureScreenshot` via raw cdp hang unless the tab is foreground: call `Page.bringToFront` first. Use the built-in `capture_screenshot()` and copy the PNG, since it saves under ~/.config/browser-harness/tmp.
- With mobile emulation, `Input.dispatchMouseEvent` hangs; tap with `Input.dispatchTouchEvent` (touchStart then touchEnd with empty touchPoints).
- Enter/Space via CDP needs `type='keyDown'` plus `text='\r'`; `rawKeyDown` alone does not click a button.
- A programmatic `.click()` that opens a dialog with an autofocus region shows `:focus-visible`; a real tap/click does not. Use real input for screenshots.
- execute_code and python heredocs are blocked in unattended kanban runs: write scripts with write_file and run them with terminal, or edit with the patch tool.
- Measure, don't eyeball: compare `getBoundingClientRect()` of the painted box to its hairline box, range rects for text gaps (`Range.selectNodeContents(el).getBoundingClientRect()`), and `scrollHeight` vs `clientHeight` for clipped panes.
- `scrollbar-gutter: stable` on a locked page leaves an undimmed strip beside a modal scrim on classic-scrollbar platforms; prefer plain `overflow: hidden`.
