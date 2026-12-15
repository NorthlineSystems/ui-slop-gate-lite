#!/usr/bin/env python3
"""UI Slop Gate Lite - measure the rendered page, not the prompt.

Opens a page in headless Chromium (Playwright) at three viewport sizes and checks:
  UG01 horizontal overflow, UG02 tap-target size, UG03 text contrast (WCAG).
Writes report.html + report.md with annotated full-page screenshots.
Exit code 1 if any FAIL, 0 otherwise, 2 if the page could not be loaded.

Automated UI heuristics - not a substitute for manual accessibility/design review.
Northline Systems Free Sampler License v1.0 - https://northlinesystems.pages.dev/
"""
from __future__ import annotations

import argparse
import html
import sys
from datetime import datetime
from pathlib import Path

VERSION = "1.0.0"

VIEWPORTS = [
    ("mobile", 375, 812),
    ("tablet", 768, 1024),
    ("desktop", 1280, 800),
]

TAP_FAIL_PX = 24   # WCAG 2.2 SC 2.5.8 (AA) minimum target size
TAP_WARN_PX = 44   # WCAG 2.5.5 / Apple HIG recommended size, only checked on mobile + tablet
MAX_LISTED = 12    # findings listed per check and viewport (the rest is counted)

NOT_IN_LITE = "UG04 AI-pattern detectors, UG05 type and spacing consistency, UG06 before/after diff, score history, Stop hook and CI action"
PRO_URL = "https://northlinesystems.pages.dev/"
DISCLAIMER = "Automated UI heuristics - not a substitute for manual accessibility/design review."

# Runs inside the page. Returns raw measurements; verdicts are computed in Python.
MEASURE_JS = r"""
() => {
  const VW = document.documentElement.clientWidth;
  const els = (window.__ugl_els = []);
  const reg = (el) => { els.push(el); return els.length - 1; };
  const out = { vw: VW, overflow: null, taps: [], texts: [], skipped: 0 };
  const cvs = document.createElement('canvas'); cvs.width = cvs.height = 1;
  const ctx = cvs.getContext('2d', { willReadFrequently: true });
  const cache = new Map();
  const rgba = (c) => {
    if (cache.has(c)) return cache.get(c);
    ctx.clearRect(0, 0, 1, 1); ctx.fillStyle = '#000'; ctx.fillStyle = c; ctx.fillRect(0, 0, 1, 1);
    const d = ctx.getImageData(0, 0, 1, 1).data; const v = [d[0], d[1], d[2], d[3] / 255];
    cache.set(c, v); return v;
  };
  const sel = (el) => {
    let s = el.tagName.toLowerCase();
    if (el.id) s += '#' + el.id;
    else if (typeof el.className === 'string' && el.className.trim()) s += '.' + el.className.trim().split(/\s+/).slice(0, 2).join('.');
    return s;
  };
  const visible = (el) => {
    const r = el.getBoundingClientRect();
    if (r.width <= 0 || r.height <= 0) return false;
    if (r.width <= 1 && r.height <= 1) return false;
    if (r.right + window.scrollX <= 0 || r.bottom + window.scrollY <= 0) return false;
    const cs = getComputedStyle(el);
    return cs.visibility === 'visible' && cs.display !== 'none' && parseFloat(cs.opacity) !== 0;
  };
  const clipped = (el) => {
    for (let p = el.parentElement; p && p !== document.body && p !== document.documentElement; p = p.parentElement) {
      if (getComputedStyle(p).overflowX !== 'visible') return true;
    }
    return false;
  };
  const snippet = (el) => (el.innerText || el.value || el.getAttribute('aria-label') || el.getAttribute('title') || '').trim().replace(/\s+/g, ' ').slice(0, 48);

  // UG01 overflow
  const de = document.documentElement, b = document.body;
  const docW = Math.max(de.scrollWidth, b ? b.scrollWidth : 0);
  if (docW > VW + 1) {
    const all = Array.from(b.querySelectorAll('*')).filter((e) => {
      const r = e.getBoundingClientRect();
      return r.right > VW + 1 && visible(e) && !clipped(e) && getComputedStyle(e).position !== 'fixed';
    });
    const set = new Set(all);
    const top = all.filter((e) => !set.has(e.parentElement)).sort((a, c) => c.getBoundingClientRect().right - a.getBoundingClientRect().right).slice(0, 6);
    out.overflow = { docW, items: top.map((e) => { const r = e.getBoundingClientRect(); return { idx: reg(e), sel: sel(e), right: Math.round(r.right), width: Math.round(r.width) }; }) };
  }

  // UG02 tap targets
  const TAP = 'a[href], button, input:not([type=hidden]), select, textarea, summary, [role=button], [role=link], [role=tab], [role=menuitem], [onclick]';
  for (const e of Array.from(document.querySelectorAll(TAP)).slice(0, 1500)) {
    if (e.disabled || !visible(e)) continue;
    const cs = getComputedStyle(e);
    if (e.tagName === 'A' && cs.display === 'inline') continue; // inline links inside text are exempt (WCAG 2.5.8)
    let r = e.getBoundingClientRect();
    if ((e.type === 'checkbox' || e.type === 'radio') && e.labels && e.labels.length) {
      const lr = e.labels[0].getBoundingClientRect();
      if (lr.width * lr.height > r.width * r.height) r = lr;
    }
    out.taps.push({ idx: reg(e), sel: sel(e), text: snippet(e), w: Math.round(r.width), h: Math.round(r.height) });
  }

  // UG03 contrast
  const over = (t, bt) => { const a = t[3]; return [t[0] * a + bt[0] * (1 - a), t[1] * a + bt[1] * (1 - a), t[2] * a + bt[2] * (1 - a), 1]; };
  const walker = document.createTreeWalker(b, NodeFilter.SHOW_ELEMENT);
  let n, scanned = 0;
  while ((n = walker.nextNode()) && scanned < 4000) {
    scanned++;
    if (['SCRIPT', 'STYLE', 'NOSCRIPT', 'OPTION', 'TEXTAREA', 'INPUT'].includes(n.tagName) || n instanceof SVGElement) continue;
    let has = false;
    for (const c of n.childNodes) { if (c.nodeType === 3 && c.nodeValue.trim().length > 0) { has = true; break; } }
    if (!has || !visible(n)) continue;
    const cs = getComputedStyle(n);
    const fgc = rgba(cs.webkitTextFillColor || cs.color);
    if (fgc[3] === 0) { out.skipped++; continue; }
    let op = 1, unknown = false; const chain = []; let opaque = false;
    for (let e = n; e && e.nodeType === 1; e = e.parentElement) {
      const s = getComputedStyle(e); op *= parseFloat(s.opacity);
      if (s.backgroundImage !== 'none') { unknown = true; break; }
      const c = rgba(s.backgroundColor); chain.push(c);
      if (c[3] >= 0.99) { opaque = true; break; }
    }
    if (unknown) { out.skipped++; continue; }
    let bg = [255, 255, 255, 1];
    for (let i = chain.length - 1; i >= 0; i--) bg = over(chain[i], bg);
    const f = over([fgc[0], fgc[1], fgc[2], fgc[3] * op], bg);
    out.texts.push({ idx: reg(n), sel: sel(n), text: snippet(n) || (n.textContent || '').trim().slice(0, 48), fg: f.slice(0, 3).map(Math.round), bg: bg.slice(0, 3).map(Math.round), size: parseFloat(cs.fontSize), weight: parseInt(cs.fontWeight, 10) || 400 });
  }
  return out;
}
"""

ANNOTATE_JS = r"""
(marks) => {
  const els = window.__ugl_els || [];
  const holder = document.createElement('div');
  holder.setAttribute('data-ugl', '1');
  holder.style.cssText = 'position:absolute;left:0;top:0;width:0;height:0;z-index:2147483647;pointer-events:none';
  for (const m of marks) {
    const el = els[m.idx]; if (!el) continue;
    const r = el.getBoundingClientRect();
    const color = m.level === 'FAIL' ? '#E5484D' : '#E8A317';
    const d = document.createElement('div');
    d.style.cssText = 'position:absolute;left:' + (r.left + window.scrollX) + 'px;top:' + (r.top + window.scrollY) + 'px;width:' + r.width + 'px;height:' + r.height + 'px;outline:2px solid ' + color + ';outline-offset:1px';
    const t = document.createElement('span');
    t.textContent = m.id;
    t.style.cssText = 'position:absolute;left:0;top:-15px;font:700 10px/13px monospace;color:#fff;background:' + color + ';padding:0 3px;white-space:nowrap';
    d.appendChild(t); holder.appendChild(d);
  }
  document.documentElement.appendChild(holder);
}
"""


def _lin(c: float) -> float:
    c = c / 255.0
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def luminance(rgb) -> float:
    r, g, b = rgb
    return 0.2126 * _lin(r) + 0.7152 * _lin(g) + 0.0722 * _lin(b)


def contrast_ratio(fg, bg) -> float:
    """WCAG 2.x contrast ratio between two [r, g, b] colours (1.0 to 21.0)."""
    l1, l2 = luminance(fg), luminance(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def is_large_text(size_px: float, weight: int) -> bool:
    return size_px >= 24 or (size_px >= 18.66 and weight >= 700)


def hexcol(rgb) -> str:
    return "#%02x%02x%02x" % tuple(int(v) for v in rgb)


def evaluate(raw: dict, vp_name: str) -> dict:
    """Turn raw measurements into findings. Pure function, unit-tested."""
    findings = {"UG01": [], "UG02": [], "UG03": []}
    if raw.get("overflow"):
        ov = raw["overflow"]
        extra = ov["docW"] - raw["vw"]
        findings["UG01"].append({
            "level": "FAIL", "idx": None, "sel": "document",
            "msg": "Page is %dpx wider than the %dpx viewport (horizontal scrollbar)" % (extra, raw["vw"]),
        })
        for it in ov["items"]:
            findings["UG01"].append({
                "level": "FAIL", "idx": it["idx"], "sel": it["sel"],
                "msg": "Sticks out to x=%dpx (element width %dpx)" % (it["right"], it["width"]),
            })
    small_screen = vp_name in ("mobile", "tablet")
    for t in raw.get("taps", []):
        m = min(t["w"], t["h"])
        label = t["sel"] + (' "%s"' % t["text"] if t["text"] else "")
        if m < TAP_FAIL_PX:
            findings["UG02"].append({"level": "FAIL", "idx": t["idx"], "sel": label,
                "msg": "Tap target %dx%dpx, below the WCAG 2.2 minimum of %dx%dpx" % (t["w"], t["h"], TAP_FAIL_PX, TAP_FAIL_PX)})
        elif m < TAP_WARN_PX and small_screen:
            findings["UG02"].append({"level": "WARN", "idx": t["idx"], "sel": label,
                "msg": "Tap target %dx%dpx, recommended minimum on touch screens is %dx%dpx" % (t["w"], t["h"], TAP_WARN_PX, TAP_WARN_PX)})
    for t in raw.get("texts", []):
        ratio = contrast_ratio(t["fg"], t["bg"])
        need = 3.0 if is_large_text(t["size"], t["weight"]) else 4.5
        if ratio + 1e-9 < need:
            label = t["sel"] + (' "%s"' % t["text"] if t["text"] else "")
            findings["UG03"].append({"level": "FAIL", "idx": t["idx"], "sel": label,
                "msg": "Contrast %.2f:1 (%s on %s), needs %.1f:1" % (ratio, hexcol(t["fg"]), hexcol(t["bg"]), need)})
    return findings


def count(findings: dict, level: str) -> int:
    return sum(1 for fs in findings.values() for f in fs if f["level"] == level)


TITLES = {
    "UG01": "Horizontal overflow",
    "UG02": "Tap-target size",
    "UG03": "Text contrast",
}


def run_page(target: str, out_dir: Path, wait_ms: int):
    from playwright.sync_api import sync_playwright

    results = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        try:
            for name, w, h in VIEWPORTS:
                ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=1, has_touch=(name == "mobile"))
                page = ctx.new_page()
                page.goto(target, wait_until="load", timeout=30000)
                try:
                    page.wait_for_load_state("networkidle", timeout=4000)
                except Exception:
                    pass
                page.wait_for_timeout(wait_ms)
                raw = page.evaluate(MEASURE_JS)
                f = evaluate(raw, name)
                marks = []
                for code, items in f.items():
                    for i, it in enumerate(items):
                        it["id"] = "%s.%d" % (code, i + 1)
                        if it["idx"] is not None:
                            marks.append({"idx": it["idx"], "level": it["level"], "id": it["id"]})
                page.evaluate(ANNOTATE_JS, marks)
                shot = "shot-%s-%d.png" % (name, w)
                page.screenshot(path=str(out_dir / shot), full_page=True)
                results.append({"name": name, "w": w, "h": h, "findings": f, "shot": shot,
                                "checked": {"taps": len(raw["taps"]), "texts": len(raw["texts"]), "skipped": raw["skipped"]}})
                ctx.close()
        finally:
            browser.close()
    return results


def verdict(results) -> str:
    fails = sum(count(r["findings"], "FAIL") for r in results)
    warns = sum(count(r["findings"], "WARN") for r in results)
    if fails:
        return "FAIL"
    return "PASS (with warnings)" if warns else "PASS"


def render_text(target: str, results) -> str:
    fails = sum(count(r["findings"], "FAIL") for r in results)
    warns = sum(count(r["findings"], "WARN") for r in results)
    lines = ["UI Slop Gate Lite %s - %s" % (VERSION, target),
             "Verdict: %s  (gate: %s)   FAIL %d · WARN %d" % (verdict(results), "BLOCK" if fails else "OPEN", fails, warns), ""]
    for r in results:
        f = r["findings"]
        lines.append("== %s %dx%d  FAIL %d · WARN %d  (checked %d tap targets, %d text elements, %d skipped: background image/gradient)" % (
            r["name"], r["w"], r["h"], count(f, "FAIL"), count(f, "WARN"), r["checked"]["taps"], r["checked"]["texts"], r["checked"]["skipped"]))
        for code in ("UG01", "UG02", "UG03"):
            items = f[code]
            if not items:
                lines.append("[PASS] %s %s" % (code, TITLES[code]))
                continue
            lines.append("[%s] %s %s - %d finding(s)" % ("FAIL" if any(i["level"] == "FAIL" for i in items) else "WARN", code, TITLES[code], len(items)))
            for it in items[:MAX_LISTED]:
                lines.append("    %s %s  %s  %s" % (it["level"], it["id"], it["sel"], it["msg"]))
            if len(items) > MAX_LISTED:
                lines.append("    ... and %d more" % (len(items) - MAX_LISTED))
        lines.append("")
    lines.append("Not checked by Lite: %s" % NOT_IN_LITE)
    lines.append(DISCLAIMER)
    return "\n".join(lines)


def render_markdown(target: str, results, stamp: str) -> str:
    fails = sum(count(r["findings"], "FAIL") for r in results)
    warns = sum(count(r["findings"], "WARN") for r in results)
    md = ["# UI Slop Gate Lite report", "", "- Target: `%s`" % target, "- Time: %s" % stamp,
          "- **Verdict: %s** (FAIL %d, WARN %d)" % (verdict(results), fails, warns), ""]
    for r in results:
        f = r["findings"]
        md += ["## %s (%dx%d): FAIL %d, WARN %d" % (r["name"], r["w"], r["h"], count(f, "FAIL"), count(f, "WARN")), "",
               "![%s](%s)" % (r["name"], r["shot"]), ""]
        for code in ("UG01", "UG02", "UG03"):
            items = f[code]
            if not items:
                md.append("- PASS %s %s" % (code, TITLES[code]))
                continue
            md.append("- **%s %s**: %d finding(s)" % (code, TITLES[code], len(items)))
            for it in items[:MAX_LISTED]:
                md.append("  - %s `%s` `%s` %s" % (it["level"], it["id"], it["sel"], it["msg"]))
            if len(items) > MAX_LISTED:
                md.append("  - ... and %d more" % (len(items) - MAX_LISTED))
        md.append("")
    md += ["Not checked by Lite: %s." % NOT_IN_LITE, "", "_%s_" % DISCLAIMER, "", "Northline Systems - %s" % PRO_URL, ""]
    return "\n".join(md)


CSS = """
:root{--navy:#0B2545;--cobalt:#1F5FD6;--bg:#f5f8fd;--fail:#E5484D;--warn:#E8A317;--pass:#1A9E5C}
*{box-sizing:border-box}body{margin:0;font:15px/1.5 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:var(--bg);color:#16233a}
header{background:var(--navy);color:#fff;padding:28px 32px;border-bottom:4px solid var(--cobalt)}
header h1{margin:0 0 4px;font-size:22px}header p{margin:0;opacity:.8;font-size:13px;word-break:break-all}
main{max-width:1180px;margin:0 auto;padding:24px 32px 48px}
.verdict{display:inline-block;padding:6px 14px;border-radius:999px;font-weight:700;color:#fff;margin:0 0 20px}
.v-FAIL{background:var(--fail)}.v-WARN{background:var(--warn)}.v-PASS{background:var(--pass)}
section{background:#fff;border:1px solid #d9e3f3;border-radius:12px;padding:20px 22px;margin:0 0 24px}
section h2{margin:0 0 12px;font-size:18px;color:var(--navy)}
.cols{display:flex;gap:24px;align-items:flex-start;flex-wrap:wrap}.cols>div{flex:1 1 360px;min-width:0}
.shot{flex:0 0 auto!important;max-width:100%}.shot img{max-width:100%;max-height:640px;border:1px solid #d9e3f3;border-radius:8px;display:block}
.sub{font-size:12px;color:#5b6b85;margin:0 0 10px}
h3{font-size:14px;margin:14px 0 6px;color:var(--navy)}ul{margin:0;padding-left:0;list-style:none}
li{padding:5px 0;border-bottom:1px solid #eef2f9;font-size:13px}
.tag{display:inline-block;min-width:44px;text-align:center;font-weight:700;font-size:11px;color:#fff;border-radius:4px;padding:1px 5px;margin-right:6px}
.t-FAIL{background:var(--fail)}.t-WARN{background:var(--warn)}.t-PASS{background:var(--pass)}
code{background:#eef2f9;border-radius:4px;padding:0 4px;font-size:12px}
footer{font-size:13px;color:#5b6b85;border-top:1px solid #d9e3f3;padding-top:16px}footer a{color:var(--cobalt)}
"""


def render_html(target: str, results, stamp: str) -> str:
    e = html.escape
    fails = sum(count(r["findings"], "FAIL") for r in results)
    warns = sum(count(r["findings"], "WARN") for r in results)
    vcls = "FAIL" if fails else ("WARN" if warns else "PASS")
    out = ["<!doctype html><html lang=en><head><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>",
           "<title>UI Slop Gate Lite report</title><style>%s</style></head><body>" % CSS,
           "<header><h1>UI Slop Gate Lite report</h1><p>%s &middot; %s</p></header><main>" % (e(target), e(stamp)),
           "<div class='verdict v-%s'>Verdict: %s &middot; FAIL %d &middot; WARN %d</div>" % (vcls, e(verdict(results)), fails, warns)]
    for r in results:
        f = r["findings"]
        out.append("<section><h2>%s &middot; %dx%d &middot; FAIL %d &middot; WARN %d</h2><div class=cols><div>" % (
            e(r["name"]), r["w"], r["h"], count(f, "FAIL"), count(f, "WARN")))
        out.append("<p class=sub>Checked %d tap targets and %d text elements (%d skipped: background image or gradient).</p>" % (
            r["checked"]["taps"], r["checked"]["texts"], r["checked"]["skipped"]))
        for code in ("UG01", "UG02", "UG03"):
            items = f[code]
            out.append("<h3>%s %s</h3><ul>" % (code, TITLES[code]))
            if not items:
                out.append("<li><span class='tag t-PASS'>PASS</span>no findings</li>")
            for it in items[:MAX_LISTED]:
                out.append("<li><span class='tag t-%s'>%s</span><code>%s</code> <code>%s</code> %s</li>" % (
                    it["level"], it["level"], e(it["id"]), e(it["sel"]), e(it["msg"])))
            if len(items) > MAX_LISTED:
                out.append("<li>... and %d more</li>" % (len(items) - MAX_LISTED))
            out.append("</ul>")
        out.append("</div><div class=shot><a href='%s'><img src='%s' alt='%s screenshot with findings outlined'></a></div></div></section>" % (
            e(r["shot"]), e(r["shot"]), e(r["name"])))
    out.append("<footer><p>Not checked by Lite: %s.</p><p>%s</p><p>Northline Systems &middot; <a href='%s'>%s</a></p></footer></main></body></html>" % (
        e(NOT_IN_LITE), e(DISCLAIMER), PRO_URL, PRO_URL))
    return "".join(out)


def to_target(arg: str) -> str:
    if arg.startswith(("http://", "https://", "file://")):
        return arg
    p = Path(arg).expanduser().resolve()
    if not p.exists():
        raise SystemExit("File not found: %s" % arg)
    return p.as_uri()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="UI Slop Gate Lite: overflow, tap-target and contrast check of a rendered page at 3 viewports.")
    ap.add_argument("target", help="URL (http://localhost:3000) or path to an .html file")
    ap.add_argument("--out", default="ui-slop-report", help="output folder for report.html, report.md and screenshots (default: ui-slop-report)")
    ap.add_argument("--wait-ms", type=int, default=300, help="extra wait after load, for animations and late rendering (default 300)")
    ap.add_argument("--version", action="version", version="UI Slop Gate Lite " + VERSION)
    args = ap.parse_args(argv)

    try:
        import playwright  # noqa: F401
    except ImportError:
        print("Playwright is missing. Install: pip install playwright && python3 -m playwright install chromium", file=sys.stderr)
        return 2
    target = to_target(args.target)
    shown = args.target
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    try:
        results = run_page(target, out_dir, args.wait_ms)
    except Exception as exc:  # page unreachable, browser missing, timeout
        print("Could not check %s: %s" % (target, exc), file=sys.stderr)
        if "Executable doesn't exist" in str(exc):
            print("Install the browser: python3 -m playwright install chromium", file=sys.stderr)
        return 2
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    (out_dir / "report.html").write_text(render_html(shown, results, stamp), encoding="utf-8")
    (out_dir / "report.md").write_text(render_markdown(shown, results, stamp), encoding="utf-8")
    print(render_text(shown, results))
    print("\nReport: %s" % (out_dir / "report.html").resolve())
    return 1 if any(count(r["findings"], "FAIL") for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
