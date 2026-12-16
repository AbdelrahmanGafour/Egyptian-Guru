"""Run each lesson's first result-returning query in the in-browser engine and compare it with the real MariaDB result."""
import json, pathlib, sys
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).parent.parent
RES = json.loads((ROOT / "src/sql/results.json").read_text())
cands = {}
for slug, r in RES.items():
    prefix = []
    for st in r["sql"]:
        if "table" in st and st.get("who", "") == "":
            cands[slug] = dict(st, code="\n".join(prefix + [st["code"]]) if prefix else st["code"])
            break
        if "error" not in st and st.get("who", "") == "":
            prefix.append(st["code"].rstrip().rstrip(";") + ";")


def norm(v):
    if v is None:
        return None
    s = str(v)
    try:
        return round(float(s), 4)
    except ValueError:
        return s


ok, bad = {}, {}
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page()
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto((ROOT / "site/sql/playground.html").as_uri())
    pg.evaluate("""() => new Promise((res, rej) => { const s = document.createElement('script'); s.src = '../assets/sqlengine.js'; s.onload = res; s.onerror = rej; document.head.appendChild(s); })""")
    pg.evaluate("async () => { window.ENG = await window.makeSqlEngine(); }")
    print("sqlite", pg.evaluate("() => window.ENG.run('select sqlite_version()').results[0].values[0][0]"))
    for slug, st in cands.items():
        out = pg.evaluate("(sql) => { window.ENG.reset(); return window.ENG.run(sql); }", st["code"])
        if "error" in out:
            bad[slug] = "error: " + out["error"]
            continue
        if not out["results"]:
            bad[slug] = "no result"
            continue
        got = out["results"][-1]
        want = st["table"]
        gcols = [c.lower() for c in got["columns"]]
        wcols = [c.lower() for c in want["cols"]]
        grows = [[norm(v) for v in r] for r in got["values"]]
        wrows = [[norm(v) for v in r] for r in want["rows"]]
        if gcols == wcols and grows == wrows:
            ok[slug] = {"sql": st["code"]}
        else:
            why = "cols" if gcols != wcols else "rows"
            bad[slug] = f"{why}: want {wcols} {wrows[:2]} got {gcols} {grows[:2]}"
    b.close()
print("page errors:", errors)
print(len(ok), "match,", len(bad), "differ,", len(RES) - len(cands), "without a plain query")
for k, v in bad.items():
    print(" ", k, v[:230])
(ROOT / "src/sql/playground_ok.json").write_text(json.dumps(ok, ensure_ascii=False, indent=1))
