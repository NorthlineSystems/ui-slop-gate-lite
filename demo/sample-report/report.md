# UI Slop Gate Lite report

- Target: `demo/broken.html`
- Time: 2026-12-15 17:44
- **Verdict: FAIL** (FAIL 29, WARN 0)

## mobile (375x812): FAIL 9, WARN 0

![mobile](shot-mobile-375.png)

- **UG01 Horizontal overflow**: 2 finding(s)
  - FAIL `UG01.1` `document` Page is 549px wider than the 375px viewport (horizontal scrollbar)
  - FAIL `UG01.2` `div#pricing` Sticks out to x=924px (element width 900px)
- **UG02 Tap-target size**: 2 finding(s)
  - FAIL `UG02.1` `a "Pricing"` Tap target 39x18px, below the WCAG 2.2 minimum of 24x24px
  - FAIL `UG02.2` `button.icon-btn "Menu"` Tap target 14x14px, below the WCAG 2.2 minimum of 24x24px
- **UG03 Text contrast**: 5 finding(s)
  - FAIL `UG03.1` `button.cta "Get started"` Contrast 1.25:1 (#ffffff on #fde68a), needs 4.5:1
  - FAIL `UG03.2` `p "Built for speed so your team never waits on a sl"` Contrast 2.26:1 (#a0aec0 on #ffffff), needs 4.5:1
  - FAIL `UG03.3` `p "Enterprise-grade protection comes standard with "` Contrast 2.26:1 (#a0aec0 on #ffffff), needs 4.5:1
  - FAIL `UG03.4` `p "Thousands of teams rely on us to get their work "` Contrast 2.26:1 (#a0aec0 on #ffffff), needs 4.5:1
  - FAIL `UG03.5` `p.fine "Prices exclude VAT. Cancel any time. This is a m"` Contrast 3.06:1 (#8a94a6 on #ffffff), needs 4.5:1

## tablet (768x1024): FAIL 11, WARN 0

![tablet](shot-tablet-768.png)

- **UG01 Horizontal overflow**: 2 finding(s)
  - FAIL `UG01.1` `document` Page is 156px wider than the 768px viewport (horizontal scrollbar)
  - FAIL `UG01.2` `div#pricing` Sticks out to x=924px (element width 900px)
- **UG02 Tap-target size**: 4 finding(s)
  - FAIL `UG02.1` `a.hide-m "Features"` Tap target 49x18px, below the WCAG 2.2 minimum of 24x24px
  - FAIL `UG02.2` `a "Pricing"` Tap target 39x18px, below the WCAG 2.2 minimum of 24x24px
  - FAIL `UG02.3` `a.hide-m "Docs"` Tap target 28x18px, below the WCAG 2.2 minimum of 24x24px
  - FAIL `UG02.4` `button.icon-btn "Menu"` Tap target 14x14px, below the WCAG 2.2 minimum of 24x24px
- **UG03 Text contrast**: 5 finding(s)
  - FAIL `UG03.1` `button.cta "Get started"` Contrast 1.25:1 (#ffffff on #fde68a), needs 4.5:1
  - FAIL `UG03.2` `p "Built for speed so your team never waits on a sl"` Contrast 2.26:1 (#a0aec0 on #ffffff), needs 4.5:1
  - FAIL `UG03.3` `p "Enterprise-grade protection comes standard with "` Contrast 2.26:1 (#a0aec0 on #ffffff), needs 4.5:1
  - FAIL `UG03.4` `p "Thousands of teams rely on us to get their work "` Contrast 2.26:1 (#a0aec0 on #ffffff), needs 4.5:1
  - FAIL `UG03.5` `p.fine "Prices exclude VAT. Cancel any time. This is a m"` Contrast 3.06:1 (#8a94a6 on #ffffff), needs 4.5:1

## desktop (1280x800): FAIL 9, WARN 0

![desktop](shot-desktop-1280.png)

- PASS UG01 Horizontal overflow
- **UG02 Tap-target size**: 4 finding(s)
  - FAIL `UG02.1` `a.hide-m "Features"` Tap target 49x18px, below the WCAG 2.2 minimum of 24x24px
  - FAIL `UG02.2` `a "Pricing"` Tap target 39x18px, below the WCAG 2.2 minimum of 24x24px
  - FAIL `UG02.3` `a.hide-m "Docs"` Tap target 28x18px, below the WCAG 2.2 minimum of 24x24px
  - FAIL `UG02.4` `button.icon-btn "Menu"` Tap target 14x14px, below the WCAG 2.2 minimum of 24x24px
- **UG03 Text contrast**: 5 finding(s)
  - FAIL `UG03.1` `button.cta "Get started"` Contrast 1.25:1 (#ffffff on #fde68a), needs 4.5:1
  - FAIL `UG03.2` `p "Built for speed so your team never waits on a sl"` Contrast 2.26:1 (#a0aec0 on #ffffff), needs 4.5:1
  - FAIL `UG03.3` `p "Enterprise-grade protection comes standard with "` Contrast 2.26:1 (#a0aec0 on #ffffff), needs 4.5:1
  - FAIL `UG03.4` `p "Thousands of teams rely on us to get their work "` Contrast 2.26:1 (#a0aec0 on #ffffff), needs 4.5:1
  - FAIL `UG03.5` `p.fine "Prices exclude VAT. Cancel any time. This is a m"` Contrast 3.06:1 (#8a94a6 on #ffffff), needs 4.5:1

Not checked by Lite: UG04 AI-pattern detectors, UG05 type and spacing consistency, UG06 before/after diff, score history, Stop hook and CI action.

_Automated UI heuristics - not a substitute for manual accessibility/design review._

Northline Systems - https://northlinesystems.pages.dev/
