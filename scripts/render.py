"""Render the demo in each browser Playwright has, check what must hold on every platform, save screenshots.

python scripts/render.py DEMO_FOLDER SHOTS_FOLDER [browser ...]   (default: chromium firefox webkit; "chrome" uses the installed Chrome)
Exits 1 when a check fails: the fonts load, a highlight is as tall as the line spacing assumes
(to the browser's rounding to whole pixels), a link opens a folded table.
"""

import platform
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

demo, shots = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
browsers = sys.argv[3:] or ["chromium", "firefox", "webkit"]
shots.mkdir(parents=True, exist_ok=True)
system = platform.system().lower()
index = demo.joinpath("index.html").as_uri()
failed = []

MEASURE = """() => {
  const fonts = ['400 16px "Report Serif"', 'italic 400 16px "Report Serif"', '700 16px "Report Serif"',
                 '400 16px "Report Sans"', '600 16px "Report Sans"'].map(f => [f, document.fonts.check(f)]);
  const m = document.querySelector('p > mark.seg0');
  const size = parseFloat(getComputedStyle(m).fontSize);
  const pad = parseFloat(getComputedStyle(m).paddingTop) + parseFloat(getComputedStyle(m).paddingBottom);
  return {fonts, size, highlight_px: m.getClientRects()[0].height - pad,
          family: getComputedStyle(document.body).fontFamily};
}"""

with sync_playwright() as p:
    for name in browsers:
        try:
            browser = p.chromium.launch(channel="chrome") if name == "chrome" else getattr(p, name).launch()
        except Exception as error:  # a browser not installed on this runner
            print(f"{name}: not available ({str(error).splitlines()[0]})")
            continue
        page = browser.new_page(viewport={"width": 1440, "height": 1000})
        page.goto(index)
        page.evaluate("document.fonts.ready")
        result = page.evaluate(MEASURE)
        missing = [f for f, ok in result["fonts"] if not ok]
        height, size = result["highlight_px"], result["size"]
        print(f"{system} {name} {browser.version}: highlight {height:.1f}px at {size:.0f}px ({height / size:.3f} em), "
              f"fonts missing: {missing or 'none'}")
        if missing:
            failed.append(f"{name}: fonts not loaded: {missing}")
        # 1.216em, give or take the browser's rounding to whole pixels (Firefox on macOS rounds ascent and descent apart).
        if abs(height - 1.216 * size) > 2:
            failed.append(f"{name}: a highlight is {height:.1f}px tall, not 1.216em ({1.216 * size:.1f}px)")
        page.screenshot(path=shots / f"{system}-{name}-top.png")
        page.evaluate("document.getElementById('text').scrollIntoView()")
        page.screenshot(path=shots / f"{system}-{name}-highlights.png")
        page.evaluate("document.getElementById('actors').scrollIntoView()")
        page.screenshot(path=shots / f"{system}-{name}-table.png")
        # A link into a folded table opens it.
        page.evaluate("document.querySelectorAll('details').forEach(d => d.open = false)")
        page.goto(index + "#actor-300")
        page.wait_for_timeout(300)
        if not page.evaluate("document.getElementById('actor-300').closest('details').open"):
            failed.append(f"{name}: a link into a folded table left it folded")
        sub = demo.joinpath("sub", "actor-7.html").as_uri()
        page.goto(sub)
        page.evaluate("document.fonts.ready")
        if not page.evaluate("document.fonts.check('400 16px \"Report Serif\"')"):
            failed.append(f"{name}: fonts not loaded on a subpage")
        browser.close()

for f in failed:
    print("FAIL", f)
sys.exit(1 if failed else 0)
