"""One visual check of an explainer page.

Usage:  python check.py <page.html> <out-folder> [--dark]

Saves a screenshot of every <figure> (figure-0.png, figure-1.png, ...) and of the top
of the page (page.png) into <out-folder>. Read those images once, fix what they show,
and don't loop. The page opens in the light theme; --dark opens it as a reader whose
system is set to dark would see it.
"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

args = [a for a in sys.argv[1:] if not a.startswith("--")]
if len(args) < 2:
    sys.exit(__doc__)
page, out = Path(args[0]).resolve(), Path(args[1]).resolve()
out.mkdir(parents=True, exist_ok=True)
with sync_playwright() as pw:
    try:
        browser = pw.chromium.launch(channel="msedge")
    except Exception:
        browser = pw.chromium.launch()
    tab = browser.new_page(viewport={"width": 1100, "height": 1000},
                           color_scheme="dark" if "--dark" in sys.argv else "light")
    tab.goto(page.as_uri())
    tab.wait_for_timeout(3000)  # fonts + mermaid
    tab.screenshot(path=str(out / "page.png"))
    for i, fig in enumerate(tab.locator("figure").all()):
        fig.screenshot(path=str(out / f"figure-{i}.png"))
        print(out / f"figure-{i}.png")
    browser.close()
print(out / "page.png")
