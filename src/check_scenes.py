"""Put every scene on contact sheets and report text that collides or leaves the picture."""
import pathlib
from playwright.sync_api import sync_playwright
from build import SCENES, scene

ROOT = pathlib.Path(__file__).parent.parent
SITE, SHOTS = ROOT / "site", ROOT / "shots"
SHOTS.mkdir(exist_ok=True)

html = "".join(f"<div class='c-{k.split('/')[0]}' data-k='{k}'><small>{k}</small>{scene(k)}</div>" for k in SCENES)
sheet = SITE / "_scenes.html"
sheet.write_text(f"<html dir='rtl'><head><meta charset='utf-8'><link rel='stylesheet' href='assets/style.css'></head><body style='display:grid;grid-template-columns:repeat(3,640px);gap:12px;padding:12px;align-items:start'>{html}</body></html>")

CHECK = """() => {
  const out = [];
  const hit = (a, b) => Math.min(a.right, b.right) - Math.max(a.left, b.left) > 3 && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 3;
  document.querySelectorAll('[data-k]').forEach(box => {
    const k = box.dataset.k, svg = box.querySelector('.stage svg'), frame = svg.getBoundingClientRect();
    const items = [...svg.querySelectorAll('.node > text, .tag rect, .node > circle')].map(el => ({el, r: el.getBoundingClientRect()}));
    items.forEach((a, i) => {
      if (a.r.left < frame.left - 2 || a.r.right > frame.right + 2 || a.r.top < frame.top - 2 || a.r.bottom > frame.bottom + 2) out.push(k + ' outside: ' + (a.el.textContent || a.el.tagName));
      items.slice(i + 1).forEach(b => {
        if (a.el.parentNode === b.el.parentNode) return;
        if (hit(a.r, b.r)) out.push(k + ' overlap: ' + (a.el.textContent || a.el.tagName) + ' / ' + (b.el.textContent || b.el.tagName));
      });
    });
  });
  document.querySelectorAll('[data-k]').forEach(box => {
    const circles = [...box.querySelectorAll('.stage .node > circle')].map(c => [+c.getAttribute('cx'), +c.getAttribute('cy'), +c.getAttribute('r')]);
    box.querySelectorAll('.stage .link path').forEach(path => {
      const len = path.getTotalLength();
      if (circles.some(([x, y, r]) => { for (let i = 0; i <= 60; i++) { const q = path.getPointAtLength(len * i / 60); if (Math.hypot(q.x - x, q.y - y) < r - 4) return true; } return false; }))
        out.push(box.dataset.k + ' arrow crosses a circle');
    });
  });
  return out;
}"""

with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_page(viewport={"width": 1968, "height": 900})
    page.goto(sheet.resolve().as_uri())
    page.evaluate("document.fonts.ready")
    problems = page.evaluate(CHECK)
    for line in problems:
        print(line)
    height = page.evaluate("document.body.scrollHeight")
    keys = [k for k in SCENES if k.startswith("refactoring/")]
    for n, start in enumerate(range(0, len(keys), 24)):
        first = page.locator(f"[data-k='{keys[start]}']").bounding_box()
        last = page.locator(f"[data-k='{keys[min(start + 23, len(keys) - 1)]}']").bounding_box()
        top = first["y"] - 4
        page.screenshot(path=SHOTS / f"scenes-ref{n}.png", full_page=True, clip={"x": 0, "y": top, "width": 1968, "height": min(height, last["y"] + last["height"] + 4) - top})
    b.close()
sheet.unlink()
print(len(SCENES), "scenes,", len(problems), "problems")
