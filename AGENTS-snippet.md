## UI gate (UI Slop Gate Lite)

After you change anything the user can see in the browser (HTML, CSS, components, layout), and before you tell the user the work is done:

1. Make sure the page is reachable (start the dev server, or use the built .html file).
2. Run: `python3 path/to/ui-slop-gate-lite/scripts/uislopgate_lite.py <url-or-html-file> --out ui-slop-report`
3. Exit code 0: fine. Exit code 1: fix every FAIL (overflow, tap targets under 24px, text contrast under 4.5:1) and run it again. Look at the annotated screenshots in `ui-slop-report/` to find the elements. Exit code 2: the page or browser did not load, fix that first.
4. Repeat at most 3 rounds. If a FAIL remains, tell the user which one and why you left it. Never say "done" or "responsive" while the gate fails, and never hide a finding by removing the check, hiding the element or disabling the viewport.
5. WARN items (tap targets under 44px on mobile) should be fixed when cheap; mention the rest.

The gate is an automated heuristic. It does not replace a manual accessibility or design review.
