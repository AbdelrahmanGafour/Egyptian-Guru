"""Run every before/after example in PHP and Python and insist that all outputs match."""
import json, pathlib, re, subprocess, sys, tempfile

SRC = pathlib.Path(__file__).parent
codes, outputs, failures = {}, {}, []

for f in sorted((SRC / "code").glob("*.txt")):
    parts = re.split(r"^=== (\S+) (php|python)\n", f.read_text(), flags=re.M)[1:]
    for slug, lang, code in zip(parts[::3], parts[1::3], parts[2::3]):
        before, _, after = code.partition("\n--- after\n")
        codes.setdefault(slug, {})[lang] = {"before": before.rstrip() + "\n"}
        if after:
            codes[slug][lang]["after"] = after.rstrip() + "\n"

with tempfile.TemporaryDirectory() as tmp:
    for slug, langs in codes.items():
        for lang, versions in langs.items():
            for which, code in versions.items():
                path = pathlib.Path(tmp) / f"{slug}_{which}.{'php' if lang == 'php' else 'py'}"
                path.write_text(code)
                cmd = ["php", "-d", "error_reporting=E_ALL", "-d", "display_errors=1", str(path)] if lang == "php" else [sys.executable, str(path)]
                run = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
                bad = run.returncode or run.stderr or "Warning:" in run.stdout or "Deprecated:" in run.stdout
                if bad:
                    failures.append((slug, lang, which, run.stdout + run.stderr))
                outputs.setdefault(slug, {}).setdefault(lang, {})[which] = run.stdout.rstrip()

shown = {}
for slug, langs in outputs.items():
    flat = {(l, w): o for l, d in langs.items() for w, o in d.items()}
    if len(set(flat.values())) != 1:
        failures.append((slug, "-", "-", "outputs differ:\n" + "\n".join(f"{k}: {v!r}" for k, v in flat.items())))
    shown[slug] = next(iter(flat.values()))

(SRC / "examples.json").write_text(json.dumps({"code": codes, "out": shown, "versions": sum(len(v) for l in codes.values() for v in l.values())}, ensure_ascii=False))
print(len(codes), "lessons,", sum(len(v) for l in codes.values() for v in l.values()), "programs,", len(failures), "failures")
for item in failures:
    print(*item)
for slug, o in shown.items():
    print(f"--- {slug}\n{o}")
