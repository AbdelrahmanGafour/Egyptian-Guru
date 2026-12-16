"""Whole-site checks: links, overflow, script errors, quiz, progress, playground, search."""
import pathlib, re, json
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).parent.parent
SITE, SHOTS = ROOT / "site", ROOT / "shots"
pages = sorted(p for p in SITE.rglob("*.html") if not p.name.startswith("_"))
bad = 0
for page in pages:
    html = page.read_text()
    for href in re.findall(r'(?:href|src)="([^"#]+)(#[^"]*)?"', html):
        t = href[0]
        if re.match(r"(https?:|mailto:|data:|javascript:)", t):
            continue
        tp = (page.parent / t).resolve()
        if not tp.exists():
            print("BROKEN", page.relative_to(SITE), t); bad += 1
print(len(pages), "pages, broken links:", bad)

errors = []
with sync_playwright() as p:
    b = p.chromium.launch()
    for width, label in ((1280, "desktop"), (375, "mobile")):
        pg = b.new_page(viewport={"width": width, "height": 860})
        pg.on("pageerror", lambda ex: errors.append(str(ex)))
        pg.on("console", lambda m: m.type == "error" and errors.append(m.text))
        for f in pages:
            pg.goto(f.as_uri())
            over = pg.evaluate("document.documentElement.scrollWidth - innerWidth")
            if over > 1:
                print("OVERFLOW", label, f.relative_to(SITE), over)
        pg.close()
    print("script errors:", errors)

    ctx = b.new_context(viewport={"width": 1280, "height": 900})
    pg = ctx.new_page()
    pg.on("pageerror", lambda ex: print("PAGEERROR", ex))
    # quiz + progress
    pg.goto((SITE / "sql/select.html").as_uri())
    quiz = pg.locator("#quiz")
    n = quiz.locator(".qn").count()
    print("quiz questions:", n)
    for i in range(n):
        q = quiz.locator(".qn").nth(i)
        q.locator(".opt[data-ok='1']").first.click()
    print("score:", quiz.locator(".score").inner_text())
    print("done after quiz:", pg.locator("button.done").get_attribute("class"), pg.evaluate("localStorage.getItem('kod:done')"))
    pg.reload()
    print("sidebar mark:", pg.locator("a[data-id='sql/select']").first.evaluate("e=>getComputedStyle(e,'::after').content + '|' + e.className"))
    pg.goto((SITE / "index.html").as_uri())
    print("meter:", pg.locator(".meter[data-course='sql']").first.inner_text()[:40])
    print("resume:", pg.locator("a.resume, #resume").count())
    # search
    pg.fill("#q", "singleton") if pg.locator("#q").count() else None
    pg.wait_for_timeout(200)
    print("search singleton:", pg.locator("#results a").all_inner_texts()[:3])
    pg.fill("#q", "JOIN")
    pg.wait_for_timeout(200)
    print("search JOIN:", pg.locator("#results a").all_inner_texts()[:4])
    # lesson playground box
    pg.goto((SITE / "sql/group-by.html").as_uri())
    box = pg.locator(".sqlbox").first
    box.locator(".go").click()
    pg.wait_for_function("document.querySelector('.sqlbox .sqlout').innerText.length>5", timeout=15000)
    print("box out:", box.locator(".sqlout").inner_text()[:120].replace("\n", " | "))
    # playground
    pg.goto((SITE / "sql/playground.html").as_uri())
    pg.locator(".pg .go").first.click()
    pg.wait_for_function("document.querySelector('.pg .sqlout').innerText.length>5", timeout=15000)
    ta = pg.locator(".pg textarea")
    ta.fill("DELETE FROM customers; SELECT COUNT(*) AS n FROM customers;")
    pg.locator(".pg .go").first.click(); pg.wait_for_timeout(500)
    print("after delete:", pg.locator(".pg .sqlout").inner_text().replace("\n", " | ")[:80])
    pg.locator(".pg .fresh").click(); ta.fill("SELECT COUNT(*) AS n FROM customers;")
    pg.locator(".pg .go").first.click(); pg.wait_for_timeout(500)
    print("after fresh:", pg.locator(".pg .sqlout").inner_text().replace("\n", " | ")[:80])
    ta.fill("SELEC oops"); pg.locator(".pg .go").first.click(); pg.wait_for_timeout(400)
    print("error shown:", pg.locator(".pg .sqlout").inner_text()[:100])
    pg.screenshot(path=SHOTS / "playground.png")
    ctx.close()
    # dark + mobile shots
    for name, url, w, scheme in (("m-home", "index.html", 375, "light"), ("m-lesson", "refactoring/extract-method.html", 375, "light"),
                                 ("d-lesson", "patterns/singleton.html", 1280, "dark"), ("m-sql", "sql/group-by.html", 375, "dark")):
        c = b.new_context(viewport={"width": w, "height": 860}, color_scheme=scheme)
        q = c.new_page(); q.goto((SITE / url).as_uri()); q.evaluate("document.fonts.ready")
        q.screenshot(path=SHOTS / f"{name}.png", full_page=(w == 375))
        c.close()
    b.close()
