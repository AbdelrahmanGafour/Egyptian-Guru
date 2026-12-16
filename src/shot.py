import sys, pathlib
from playwright.sync_api import sync_playwright
site = pathlib.Path(__file__).parent.parent / "site"
out = pathlib.Path(__file__).parent.parent / "shots"; out.mkdir(exist_ok=True)
jobs = [a.split("@") for a in sys.argv[1:]]  # page@WIDTH@mode
with sync_playwright() as p:
    b = p.chromium.launch()
    for job in jobs:
        page_path, w, *rest = job
        pg = b.new_page(viewport={"width": int(w), "height": 900})
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto((site / page_path).as_uri())
        if "dark" in rest:
            pg.evaluate("document.documentElement.dataset.theme='dark'")
        pg.wait_for_timeout(300)
        name = page_path.replace("/", "_").replace(".html", "") + f"_{w}" + ("_dark" if "dark" in rest else "") + ".png"
        pg.screenshot(path=str(out / name), full_page="full" in rest)
        print(name, errs)
    b.close()
