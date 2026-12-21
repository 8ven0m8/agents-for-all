# Single-file page builds: pitfalls that cost time

- **Unattended sessions block heredocs, `python -c` and execute_code.** Write the file in parts with write_file (head/CSS, markup+script start, script end) and join them with `cat a b c > out.html`. Reuse a data block by `sed -n 'A,Bp' old.html` rather than retyping it.
- **Verify embedded data against the source of truth in the browser**, not by eye: click every row, read the rendered text, compare with the JSON in the same browser_exec call (39/39 exact match is the bar).
- **Sticky side pane in a grid gets pushed under the sticky toolbar at the end of the page** because the grid row ends with the list. Fix: make the pane (and rail) wrapper `align-self: stretch` with a negative `margin-block-end` roughly equal to the footer height, and put the `position: sticky` element inside that wrapper.
- **`input.clientWidth` on `type=search` returns the inner text width in Chromium**, so padding arithmetic on it is wrong. Use `getBoundingClientRect().width - borders - paddings` when checking that a placeholder fits.
- **Placeholder clipping at 320px came from reserved right padding** (for a kbd hint and a clear button that were not shown). Reserve it only while those controls exist.
- **Real key events over CDP**: Enter needs `text:'\r'` and `windowsVirtualKeyCode:13` to activate a button; Space needs `text:' '`. Tab needs `windowsVirtualKeyCode:9`. Without these the key silently does nothing.
- **Programmatic `.click()` makes `:focus-visible` rings appear** (no pointer history). For screenshots meant to show the mouse state, use `click_at_xy` on the element's centre.
- **`url()` inside a CSS custom property set inline resolves against the stylesheet, not the page**, so `style="--bg:url(images/x.png)"` used in `css/app.css` 404s at `css/images/`. Use a real `<img>` for blurred backdrops, or absolute paths.
- **Screenshots hang after `new_tab`**: call `cdp('Page.bringToFront')` before `Page.captureScreenshot` (a backgrounded tab times out at 5s). Stale tabs from earlier `new_tab` calls cause this.
- **Web3Forms (and other Cloudflare-fronted APIs) answer headless Chrome with a bot challenge**, so a `fetch` shows 'Failed to fetch'. Don't try to bypass it: verify the submit handler with `window.fetch` stubbed (check payload fields, success and failure UI) and tell the owner the live send is untested.
- **Unattended runs block `git rm -r`, `rm -r` and heredoc scripts**: delete with explicit file paths plus `rmdir`, and patch files with the patch tool or sed.
- **A seeded count that is formatted as `1.2k` hides a +1 vote.** Show full numbers below 10k so the vote visibly changes.
- **browser_exec helpers**: functions in agent_helpers.py do not see `cdp`/`js`; define helpers inside each call. Save screenshots straight to the deliverable folder with `Page.captureScreenshot` + base64.
