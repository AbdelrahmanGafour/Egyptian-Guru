"""Run every example and save its real output, so pages show what the code prints."""
import json, os, pathlib, re, shutil, subprocess, sys

SRC = pathlib.Path(__file__).parent
codes, outputs, failures = {}, {}, []

for f in sorted((SRC / "code").glob("*.txt")):
    parts = re.split(r"^=== (\S+) (php|python|js|ts|java)\n", f.read_text(encoding="utf-8"), flags=re.M)[1:]
    for slug, lang, code in zip(parts[::3], parts[1::3], parts[2::3]):
        codes.setdefault(slug, {})[lang] = code.rstrip() + "\n"

EXT = {"php": "php", "python": "py", "js": "js", "ts": "ts", "java": "java"}
NODE = shutil.which("node")
JAVA = shutil.which("java")
skipped = set()


def command(lang, path):
    if lang == "php":
        return ["php", "-d", "error_reporting=E_ALL", "-d", "display_errors=1", str(path)]
    if lang == "python":
        return [sys.executable, str(path)]
    if lang in ("js", "ts"):
        return [NODE, str(path)] if NODE else None
    return [JAVA, str(path)] if JAVA else None   # Java 11+ runs a single source file directly


tmp = pathlib.Path(os.environ.get("TEMP") or os.environ.get("TMPDIR") or "/tmp") / "egyptian-guru-examples"
tmp.mkdir(parents=True, exist_ok=True)
if True:
    for slug, langs in codes.items():
        for lang, code in langs.items():
            path = pathlib.Path(tmp) / f"{slug}.{EXT[lang]}"
            path.write_text(code, encoding="utf-8")
            cmd = command(lang, path)
            if cmd is None:
                skipped.add(lang)
                continue
            run = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", timeout=60)
            bad = run.returncode or (run.stderr and lang in ("php", "python")) or "Warning:" in run.stdout or "Deprecated:" in run.stdout
            if bad:
                failures.append((slug, lang, run.stdout + run.stderr))
            outputs.setdefault(slug, {})[lang] = run.stdout.rstrip()

(SRC / "examples.json").write_text(json.dumps({"code": codes, "out": outputs}, ensure_ascii=False))
print(len(codes), "patterns,", sum(map(len, codes.values())), "files,", len(failures), "failures")
if skipped:
    print("skipped (toolchain missing):", ", ".join(sorted(skipped)))
for item in failures:
    print(*item)

norm = lambda s: re.sub(r"\b(True|False)\b", lambda m: m.group().lower(), s or "")

# every other language should print what the Python version prints
for slug, o in outputs.items():
    ref = o.get("python")
    for lang, out in o.items():
        if lang not in ("php", "python") and norm(out) != norm(ref):
            print(f"DIFF {slug} {lang}: {out!r} != python {ref!r}")
if "--show" in sys.argv:
    for slug, o in outputs.items():
        print(f"--- {slug}")
        for lang, out in o.items():
            print(f"  {lang}: {out!r}")
