# UI Slop Gate Lite: measure the rendered page, not the prompt

**Free check for web pages built by Claude Code, Cursor, Codex and other AI coding agents.** It opens your page in headless Chromium at three screen sizes, measures what was actually rendered and fails on horizontal overflow, tiny tap targets and unreadable text. Python + Playwright, read-only, no account, no network calls of its own.

![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-1F5FD6.svg) ![License: Free Sampler](https://img.shields.io/badge/License-Free%20Sampler-1F5FD6.svg) ![Engine: Playwright](https://img.shields.io/badge/engine-Playwright%20Chromium-0B2545.svg) [![tests](https://github.com/NorthlineSystems/ui-slop-gate-lite/actions/workflows/tests.yml/badge.svg)](https://github.com/NorthlineSystems/ui-slop-gate-lite/actions/workflows/tests.yml)

Prompt rules ask the agent to "make it accessible". This tool **checks the result** and gives a pass/fail exit code the agent can act on before it says "done".

![Sample report: overflow, tap targets and contrast findings outlined on a mobile screenshot](docs/sample-report.png)

## What it checks

| ID | Finds | Level |
|---|---|---|
| UG01 | **Horizontal overflow**: the page is wider than the viewport (sideways scrollbar on phones), plus the outermost elements that stick out | FAIL |
| UG02 | **Tap-target size**: buttons, links and inputs below 24x24 px (WCAG 2.2 AA, FAIL) or, on mobile and tablet, below 44x44 px (WARN) | FAIL / WARN |
| UG03 | **Text contrast**: text below 4.5:1 (3:1 for large text) against its real background colour, computed from the rendered styles | FAIL |

Each check runs at **375x812 (mobile), 768x1024 (tablet) and 1280x800 (desktop)**. Findings are outlined on a full-page screenshot, so you and your agent see exactly where the problem is. Exit code 1 on FAIL, so it works as a CI step or an agent gate.

## Short example

```text
$ python3 scripts/uislopgate_lite.py demo/broken.html --out ui-slop-report
Verdict: FAIL  (gate: BLOCK)   FAIL 29 · WARN 0

== mobile 375x812  FAIL 9 · WARN 0
[FAIL] UG01 Horizontal overflow - 2 finding(s)
    FAIL UG01.1  document  Page is 549px wider than the 375px viewport (horizontal scrollbar)
```

## Quick start (2 minutes)

```bash
git clone https://github.com/NorthlineSystems/ui-slop-gate-lite.git
pip install playwright
python3 -m playwright install chromium

# a local dev server or a deployed URL
python3 ui-slop-gate-lite/scripts/uislopgate_lite.py http://localhost:3000
# or a plain HTML file
python3 ui-slop-gate-lite/scripts/uislopgate_lite.py index.html --out ui-slop-report
```

Open `ui-slop-report/report.html` (or `report.md`) to see the screenshots. Exit codes: `0` no FAIL, `1` at least one FAIL, `2` page or browser could not be loaded.

## Use it as a gate for your agent

Copy [AGENTS-snippet.md](AGENTS-snippet.md) into your `AGENTS.md`, `CLAUDE.md` or a Cursor rule, or install the skill from [skills/ui-slop-gate-lite/SKILL.md](skills/ui-slop-gate-lite/SKILL.md) (Claude Code: copy the folder to `.claude/skills/`). The agent then runs the check after every UI change and fixes every FAIL before it reports the work as done.

## Example output (bundled sample page)

`python3 scripts/uislopgate_lite.py demo/broken.html --out demo/sample-report` checks [demo/broken.html](demo/broken.html), a deliberately broken landing page (a made-up company, no real brand). The full generated report, with screenshots, is in [demo/sample-report/](demo/sample-report/report.md).

```text
UI Slop Gate Lite 1.0.0 - demo/broken.html
Verdict: FAIL  (gate: BLOCK)   FAIL 29 · WARN 0

== mobile 375x812  FAIL 9 · WARN 0  (checked 3 tap targets, 17 text elements, 2 skipped: background image/gradient)
[FAIL] UG01 Horizontal overflow - 2 finding(s)
    FAIL UG01.1  document  Page is 549px wider than the 375px viewport (horizontal scrollbar)
    FAIL UG01.2  div#pricing  Sticks out to x=924px (element width 900px)
[FAIL] UG02 Tap-target size - 2 finding(s)
    FAIL UG02.1  a "Pricing"  Tap target 39x18px, below the WCAG 2.2 minimum of 24x24px
    FAIL UG02.2  button.icon-btn "Menu"  Tap target 14x14px, below the WCAG 2.2 minimum of 24x24px
[FAIL] UG03 Text contrast - 5 finding(s)
    FAIL UG03.1  button.cta "Get started"  Contrast 1.25:1 (#ffffff on #fde68a), needs 4.5:1
    FAIL UG03.2  p "Built for speed so your team never waits on a sl"  Contrast 2.26:1 (#a0aec0 on #ffffff), needs 4.5:1
    FAIL UG03.3  p "Enterprise-grade protection comes standard with "  Contrast 2.26:1 (#a0aec0 on #ffffff), needs 4.5:1
    FAIL UG03.4  p "Thousands of teams rely on us to get their work "  Contrast 2.26:1 (#a0aec0 on #ffffff), needs 4.5:1
    FAIL UG03.5  p.fine "Prices exclude VAT. Cancel any time. This is a m"  Contrast 3.06:1 (#8a94a6 on #ffffff), needs 4.5:1

[... tablet and desktop sections omitted here, same format ...]

Not checked by Lite: UG04 AI-pattern detectors, UG05 type and spacing consistency, UG06 before/after diff, score history, Stop hook and CI action
Automated UI heuristics - not a substitute for manual accessibility/design review.
```

[demo/clean.html](demo/clean.html) is the same layout built correctly and passes (exit code 0).

Annotated mobile screenshot of the broken page (red outline = FAIL, the page really is wider than the phone screen):

![Mobile screenshot with findings outlined](docs/sample-mobile-annotated.png)

## Lite vs Pro

| | Lite (this repo, free) | UI Slop Gate Pro |
|---|:---:|:---:|
| UG01 horizontal overflow at 3 viewports | ✅ | ✅ |
| UG02 tap-target size | ✅ | ✅ |
| UG03 text contrast (WCAG) | ✅ | ✅ |
| HTML + Markdown report with annotated screenshots | ✅ | ✅ |
| Agent skill and AGENTS.md snippet | ✅ | ✅ |
| 12 AI-look detectors | | ✅ |
| Design-token checks | | ✅ |
| 0–100 score with history | | ✅ |
| Before/after diff | | ✅ |
| Stop hook for Claude Code, GitHub Action, custom viewports and config file | | ✅ |

## Pro version

**UI Slop Gate Pro** adds the following on top of the Lite checks:

- **12 AI-look detectors** (purple/indigo gradients, emoji icon grids, repeated identical cards, template hero and more), each with a fix hint
- **design-token checks** against your own `tokens.json`, CSS variables or Tailwind config, with the nearest token for every off-system value
- a **0–100 score with history** and a **before/after diff** with screenshot pairs
- a **Stop hook** for Claude Code and a **GitHub Action**, plus a Cursor rule and an AGENTS.md snippet

UI Slop Gate Pro details and purchase: see the primary link at the end of this README.

## How it works

The script loads the page in headless Chromium, waits for it to settle, and reads real layout boxes and computed styles for every element. For contrast it composites the text colour over the stacked background colours (including opacity) and applies the WCAG formula. Text on a background image or gradient cannot be measured this way, so it is skipped and counted in the report (never reported as a pass or fail). Inline links inside sentences are exempt from the tap-target check, as in WCAG 2.2.

**Automated UI heuristics, not a substitute for manual accessibility/design review.** It can miss problems (for example text over photos, focus order, screen-reader labels) and it can flag things that are fine. Read the findings before you act on them.

## Support

Questions, bug reports or a false positive? Open an issue in this repository, or email northlinesystems@proton.me with the command you ran, the output and your Python and Playwright versions. Please do not paste private code or credentials into a public issue.

**Primary link: [UI Slop Gate Pro on Payhip](https://payhip.com/b/OviDL)**

## Tests

```bash
pip install playwright && python3 -m playwright install chromium
python3 -m unittest discover -s tests -v
```

The unit tests run without a browser; the end-to-end tests (broken page fails, clean page passes) are skipped when Chromium is not installed.

## License

Free to use, modify and share (Northline Systems Free Sampler License v1.0, see [LICENSE](LICENSE)); not for resale. Questions: northlinesystems@proton.me

Automated UI heuristics — not a substitute for manual accessibility/design review.

