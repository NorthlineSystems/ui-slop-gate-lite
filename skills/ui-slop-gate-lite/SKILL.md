---
name: ui-slop-gate-lite
description: Run UI Slop Gate Lite on a web page after changing UI code, to measure overflow, tap-target size and text contrast at mobile, tablet and desktop widths before reporting the work as done.
---

# UI Slop Gate Lite

Use this skill whenever you changed HTML, CSS, templates or components that affect what a page looks like, and before you say the UI is finished, responsive or accessible.

## Setup (once per machine)

```bash
pip install playwright
python3 -m playwright install chromium
```

## Run

```bash
python3 <path-to-this-repo>/scripts/uislopgate_lite.py <http-url | file.html> --out ui-slop-report
```

Start the dev server first if you check a URL. It renders the page at 375x812, 768x1024 and 1280x800 and writes `report.html`, `report.md` and one annotated screenshot per viewport to the output folder.

## Read the result

| Exit code | Meaning | What to do |
|---|---|---|
| 0 | No FAIL | You may continue. Mention any WARN that you did not fix. |
| 1 | At least one FAIL | Fix each FAIL, run again. |
| 2 | Page or browser could not be loaded | Fix the URL, the server or the Playwright install first. |

Checks: **UG01** horizontal overflow (page wider than the viewport), **UG02** tap targets (FAIL under 24x24 px, WARN under 44x44 px on mobile and tablet), **UG03** text contrast (FAIL under 4.5:1, 3:1 for large text).

## How to fix common findings

- **UG01 overflow**: find the element named in the finding. Give wide content `max-width: 100%`, use flex/grid wrapping, or put wide tables in a container with `overflow-x: auto`. Do not hide the overflow with `overflow-x: hidden` on body.
- **UG02 tap targets**: give buttons and links `min-height: 44px` and `min-width: 44px` (padding is fine; the clickable box counts).
- **UG03 contrast**: darken the text or lighten the background until the ratio shown in the finding reaches the number it asks for. Keep the brand hue, change the lightness.

## Rules

- Do at most 3 fix-and-rerun rounds, then report what is left and why.
- Never claim the page is responsive or accessible while the gate fails.
- Do not game the check: no removing elements, hiding content, shrinking the viewport or editing the script.
- Text on gradients or images is skipped by the tool. Check those by looking at the screenshot.
- This is an automated heuristic, not a substitute for manual accessibility/design review.
