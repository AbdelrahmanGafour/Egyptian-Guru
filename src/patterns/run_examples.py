"""Run every example and save its real output, so pages show what the code prints."""
import json, pathlib, re, subprocess, sys, tempfile

SRC = pathlib.Path(__file__).parent
codes, outputs, failures = {}, {}, []

for f in sorted((SRC / "code").glob("*.txt")):
    parts = re.split(r"^=== (\S+) (php|python)\n", f.read_text(), flags=re.M)[1:]
    for slug, lang, code in zip(parts[::3], parts[1::3], parts[2::3]):
        codes.setdefault(slug, {})[lang] = code.rstrip() + "\n"

with tempfile.TemporaryDirectory() as tmp:
    for slug, langs in codes.items():
        for lang, code in langs.items():
            path = pathlib.Path(tmp) / f"{slug}.{'php' if lang == 'php' else 'py'}"
            path.write_text(code)
            cmd = ["php", "-d", "error_reporting=E_ALL", "-d", "display_errors=1", str(path)] if lang == "php" else [sys.executable, str(path)]
            run = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
            bad = run.returncode or run.stderr or "Warning:" in run.stdout or "Deprecated:" in run.stdout
            if bad:
                failures.append((slug, lang, run.stdout + run.stderr))
            outputs.setdefault(slug, {})[lang] = run.stdout.rstrip()

(SRC / "examples.json").write_text(json.dumps({"code": codes, "out": outputs}, ensure_ascii=False))
print(len(codes), "patterns,", sum(map(len, codes.values())), "files,", len(failures), "failures")
for item in failures:
    print(*item)
for slug, o in outputs.items():
    print(f"--- {slug}\n  php: {o['php']!r}\n  py : {o['python']!r}")
