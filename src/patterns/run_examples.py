"""Run every example and save its real output, so pages show what the code prints."""
import json, os, pathlib, re, shutil, subprocess, sys

SRC = pathlib.Path(__file__).parent
codes, outputs, failures = {}, {}, []

for f in sorted((SRC / "code").glob("*.txt")):
    parts = re.split(r"^=== (\S+) (php|python|js|ts|java|cs|cpp)\n", f.read_text(encoding="utf-8"), flags=re.M)[1:]
    for slug, lang, code in zip(parts[::3], parts[1::3], parts[2::3]):
        codes.setdefault(slug, {})[lang] = code.rstrip() + "\n"

EXT = {"php": "php", "python": "py", "js": "js", "ts": "ts", "java": "java", "cs": "cs", "cpp": "cpp"}
NODE = shutil.which("node")
JAVA = shutil.which("java")
DOTNET = shutil.which("dotnet")
GXX = shutil.which("g++")
CSPROJ = """<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <OutputType>Exe</OutputType>
    <TargetFramework>net8.0</TargetFramework>
    <Nullable>disable</Nullable>
    <ImplicitUsings>disable</ImplicitUsings>
    <InvariantGlobalization>true</InvariantGlobalization>
    <TreatWarningsAsErrors>false</TreatWarningsAsErrors>
  </PropertyGroup>
</Project>
"""
skipped = set()


def run_compiled(lang, path):
    """C# (a tiny dotnet project) and C++ (g++ -std=c++20): build first, then run."""
    work = path.parent / f"build-{lang}"
    work.mkdir(exist_ok=True)
    if lang == "cs":
        if not DOTNET:
            return None
        (work / "app.csproj").write_text(CSPROJ)
        (work / "Program.cs").write_text(path.read_text(encoding="utf-8"), encoding="utf-8")
        build = subprocess.run([DOTNET, "build", "-c", "Release", "-o", str(work / "out"), "--nologo", "-v", "q"],
                               cwd=work, capture_output=True, text=True, encoding="utf-8", timeout=300)
        if build.returncode:
            return build
        return subprocess.run([DOTNET, str(work / "out" / "app.dll")], capture_output=True, text=True, encoding="utf-8", timeout=60)
    if not GXX:
        return None
    exe = work / (path.stem + ".exe")
    build = subprocess.run([GXX, "-std=c++20", "-Wall", "-Wextra", "-static", str(path), "-o", str(exe)], capture_output=True, text=True, encoding="utf-8", timeout=120)
    if build.returncode or build.stderr:
        return build
    return subprocess.run([str(exe)], capture_output=True, text=True, encoding="utf-8", timeout=60)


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
            if lang in ("cs", "cpp"):
                run = run_compiled(lang, path)
                if run is None:
                    skipped.add(lang)
                    continue
            else:
                cmd = command(lang, path)
                if cmd is None:
                    skipped.add(lang)
                    continue
                run = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", timeout=60)
            bad = run.returncode or (run.stderr and lang in ("php", "python", "cpp")) or "Warning:" in run.stdout or "Deprecated:" in run.stdout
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
