"""How many examples have a line-by-line player in each language: python src/oop/trace_coverage.py [--why]"""
import json, pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
import oop_langs as G

ex = json.loads((HERE / "examples.json").read_text(encoding="utf-8"))["code"]
tr = json.loads((HERE / "traces.json").read_text(encoding="utf-8"))
for lang in G.ALL:
    ok = 0
    for k, t in tr.items():
        r = G.translate(t, ex[k]["python"], ex[k][lang], lang)
        ok += bool(r)
        if not r and "--why" in sys.argv:
            print("  ", lang, k, "|", G.translate.why)
    print(f"{lang}: {ok}/{len(tr)}")
