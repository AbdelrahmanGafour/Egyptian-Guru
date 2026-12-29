"""Shared example runner: executes every code example of a course and saves its real output.

Usage from a course folder:  python run_examples.py [slug ...] [--show] [--jobs N]
Entries named `<slug>~st` are starter code for challenges: they are stored but never run.
"""
import json, os, pathlib, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

LANGS = ("php", "python", "js", "ts", "java", "cs", "cpp")
EXT = {"php": "php", "python": "py", "js": "js", "ts": "ts", "java": "java", "cs": "cs", "cpp": "cpp"}
CSPROJ = """<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <OutputType>Exe</OutputType>
    <TargetFramework>net8.0</TargetFramework>
    <Nullable>disable</Nullable>
    <ImplicitUsings>disable</ImplicitUsings>
    <InvariantGlobalization>true</InvariantGlobalization>
    <LangVersion>{lang}</LangVersion>
  </PropertyGroup>
</Project>
"""
TOOL = {"php": "php", "node": "node", "java": "java", "dotnet": "dotnet", "g++": "g++"}


MARK = re.compile(r"^(\s*)(?:#|//)\s*(>>>|<<<)\s*(.*)$")


def split_challenge(code, lang):
    """A challenge solution marks the part the learner writes between `>>> label` and `<<<` comments.
    Returns (clean solution, starter) where the starter has that part replaced by one TODO comment."""
    token = "#" if lang == "python" else "//"
    solution, starter, inside = [], [], False
    for line in code.split("\n"):
        m = MARK.match(line)
        if m and m[2] == ">>>":
            inside = True
            opened = next((x for x in reversed(starter) if x.strip() and not x.strip().startswith("#")), "").rstrip().endswith(":")
            starter.append(f"{m[1]}{token} TODO: {m[3] or 'اكتب الكود هنا'}")
            if lang == "python" and opened and len(m[1]) > 0:
                starter.append(f"{m[1]}pass")  # keeps an empty block valid
        elif m and m[2] == "<<<":
            inside = False
        else:
            solution.append(line)
            if not inside:
                starter.append(line)
    return "\n".join(solution), "\n".join(starter)


def wrap(lang, code):
    """Guide steps (`slug#n`) are written as declarations, a line `@@`, then the statements of main: add the program boilerplate.
    A second `@@` starts the static functions of the Main class (Java, C#)."""
    lines = code.strip("\n").split("\n")
    decl, main = (lines[:lines.index("@@")], lines[lines.index("@@") + 1:]) if "@@" in lines else ([], lines)
    main, extra_fns = (main[:main.index("@@")], main[main.index("@@") + 1:]) if "@@" in main else (main, [])
    ind = lambda ls, n: "\n".join((" " * n + x) if x.strip() else x for x in ls)
    fns = "\n" + ind(extra_fns, 4) + "\n" if extra_fns else ""
    body = "\n".join(decl)
    if lang == "php":
        return "<?php\n" + body + ("\n\n" if body else "") + "\n".join(main) + "\n"
    if lang in ("python", "js", "ts"):
        return body + ("\n\n" if body else "") + "\n".join(main) + "\n"
    head = {"java": "import ", "cs": "using ", "cpp": "#include "}[lang]
    extra = [x for x in decl if x.startswith(head)]
    body = "\n".join(x for x in decl if not x.startswith(head))
    if lang == "java":
        imports = list(dict.fromkeys(["import java.util.*;"] + extra))
        return "\n".join(imports) + "\n\npublic class Main {\n    public static void main(String[] args) {\n" + ind(main, 8) + "\n    }\n" + fns + "}\n" + ("\n" + body + "\n" if body else "")
    if lang == "cs":
        usings = list(dict.fromkeys(["using System;", "using System.Collections.Generic;", "using System.Linq;"] + extra))
        return "\n".join(usings) + "\n\nclass Program\n{\n    static void Main()\n    {\n" + ind(main, 8) + "\n    }\n" + fns + "}\n" + ("\n" + body + "\n" if body else "")
    includes = list(dict.fromkeys(f"#include <{h}>" for h in "iostream string vector memory map sstream algorithm".split())) + extra
    return "\n".join(includes) + "\n\n" + body + ("\n\n" if body else "") + "int main() {\n" + ind(main, 4) + "\n}\n"


def run(cmd, cwd=None, timeout=120):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", timeout=timeout)


def csharp_compiler(dotnet):
    """The SDK's own C# compiler and the .NET 8 reference assemblies: the same compiler `dotnet build` calls, without MSBuild's startup.
    None when they are not where the SDK normally puts them (the caller then uses `dotnet build`)."""
    home = pathlib.Path(dotnet).resolve().parent
    num = lambda p: [int(x) for x in re.findall(r"\d+", p.name)]
    csc = sorted((home / "sdk").glob("*/Roslyn/bincore/csc.dll"), key=lambda p: num(p.parents[2]))
    refs = sorted((home / "packs" / "Microsoft.NETCore.App.Ref").glob("8.*"), key=num)
    libs = sorted((refs[-1] / "ref" / "net8.0").glob("*.dll")) if refs else []
    return (csc[-1], libs) if csc and libs else None


RUNTIME = '{"runtimeOptions": {"tfm": "net8.0", "framework": {"name": "Microsoft.NETCore.App", "version": "8.0.0"}, "configProperties": {"System.Globalization.Invariant": true}}}'


def execute(lang, path, work, python_exe, opts):
    """One example -> CompletedProcess, or None when its toolchain is missing."""
    if lang == "php":
        return run(["php", "-d", "error_reporting=E_ALL", "-d", "display_errors=1", str(path)]) if shutil.which("php") else None
    if lang == "python":
        return run([python_exe, str(path)])
    if lang in ("js", "ts"):
        return run([shutil.which("node"), str(path)]) if shutil.which("node") else None
    if lang == "java":
        return run([shutil.which("java"), str(path)]) if shutil.which("java") else None
    work.mkdir(parents=True, exist_ok=True)
    if lang == "cs":
        dotnet = shutil.which("dotnet")
        if not dotnet:
            return None
        if tools := csharp_compiler(dotnet):
            (work / "app.rsp").write_text("\n".join(["-nologo", "-noconfig", "-optimize+", "-langversion:" + opts["cs"], "-out:app.dll"] + [f'-r:"{x}"' for x in tools[1]] + [f'"{path}"']), encoding="utf-8")
            (work / "app.runtimeconfig.json").write_text(RUNTIME)
            built = run([dotnet, "exec", str(tools[0]), "@app.rsp"], cwd=work)
            return built if built.returncode else run([dotnet, "exec", str(work / "app.dll")], timeout=60)
        (work / "app.csproj").write_text(CSPROJ.replace("{lang}", opts["cs"]))
        (work / "Program.cs").write_text(path.read_text(encoding="utf-8"), encoding="utf-8")
        built = run([dotnet, "build", "-c", "Release", "-o", str(work / "out"), "--nologo", "-v", "q"], cwd=work, timeout=300)
        return built if built.returncode else run([dotnet, str(work / "out" / "app.dll")], timeout=60)
    gxx = shutil.which("g++")
    if not gxx:
        return None
    exe = work / (path.stem + ".exe")
    built = run([gxx, "-std=" + opts["cpp"], "-Wall", "-Wextra", "-static", str(path), "-o", str(exe)])
    return built if built.returncode or built.stderr else run([str(exe)], timeout=60)


def main(src, argv=None, cs="latest", cpp="c++20"):
    opts = {"cs": cs, "cpp": cpp}
    src = pathlib.Path(src)
    argv = sys.argv[1:] if argv is None else argv
    only = [a for a in argv if not a.startswith("--")]
    jobs = int(argv[argv.index("--jobs") + 1]) if "--jobs" in argv else 4
    only = [a for a in only if not a.isdigit()]

    codes = {}
    for f in sorted((src / "code").glob("*.txt")):
        parts = re.split(r"^=== (\S+) (php|python|js|ts|java|cs|cpp)\n", f.read_text(encoding="utf-8"), flags=re.M)[1:]
        for slug, lang, code in zip(parts[::3], parts[1::3], parts[2::3]):
            code = code.rstrip() + "\n"
            if "#" in slug:  # a guide step: boilerplate, then its practice region becomes the starter
                code = wrap(lang, code)
                code, starter = split_challenge(code, lang)
                codes.setdefault(slug + "~st", {})[lang] = starter.rstrip() + "\n"
                code = code.rstrip() + "\n"
            elif slug.endswith("~ch"):
                code, starter = split_challenge(code, lang)
                codes.setdefault(slug[:-3] + "~st", {})[lang] = starter.rstrip() + "\n"
                code = code.rstrip() + "\n"
            codes.setdefault(slug, {})[lang] = code

    saved = src / "examples.json"
    old = json.loads(saved.read_text(encoding="utf-8")) if saved.exists() and only else {"out": {}}
    outputs = {k: v for k, v in old.get("out", {}).items() if k in codes}
    failures, skipped = [], set()
    tmp = pathlib.Path(os.environ.get("TEMP") or os.environ.get("TMPDIR") or "/tmp") / f"egyptian-guru-{src.name}"
    tmp.mkdir(parents=True, exist_ok=True)

    tasks = [(slug, lang, code) for slug, langs in codes.items() for lang, code in langs.items()
             if not slug.endswith("~st") and (not only or any(slug == o or re.split(r"[~#]", slug)[0] == o for o in only))]

    def job(task):
        slug, lang, code = task
        safe = slug.replace("~", "_").replace("#", "_s")
        folder = tmp / f"{safe}-{lang}"
        folder.mkdir(exist_ok=True)
        # Java's source launcher and Judge0 both want the first class; the file name is free
        path = folder / f"{safe.replace('-', '_')}.{EXT[lang]}"
        path.write_text(code, encoding="utf-8")
        try:
            return task, execute(lang, path, folder / "build", sys.executable, opts)
        except subprocess.TimeoutExpired:
            return task, subprocess.CompletedProcess([], 99, "", "timeout")

    with ThreadPoolExecutor(jobs) as pool:
        for (slug, lang, _), res in pool.map(job, tasks):
            if res is None:
                skipped.add(lang)
                continue
            bad = res.returncode or (res.stderr and lang in ("php", "python", "cpp")) or "Warning:" in res.stdout or "Deprecated:" in res.stdout
            if bad:
                failures.append((slug, lang, (res.stdout + res.stderr)[:1500]))
            outputs.setdefault(slug, {})[lang] = res.stdout.rstrip().replace("\r\n", "\n")

    saved.write_text(json.dumps({"code": codes, "out": outputs}, ensure_ascii=False), encoding="utf-8")
    print(len(codes), "entries,", sum(map(len, codes.values())), "files,", len(failures), "failures")
    if skipped:
        print("skipped (toolchain missing):", ", ".join(sorted(skipped)))
    for item in failures:
        print(*item)

    norm = lambda s: re.sub(r"\b(True|False)\b", lambda m: m.group().lower(), s or "")
    diffs = 0
    for slug, o in outputs.items():
        ref = o.get("python")
        for lang, out in o.items():
            if lang != "python" and norm(out) != norm(ref):
                if lang in ("php",) and src.name == "patterns":
                    continue  # the pattern course allows PHP to differ from Python
                diffs += 1
                print(f"DIFF {slug} {lang}: {out!r} != python {ref!r}")
    if "--show" in argv:
        for slug, o in outputs.items():
            print(f"--- {slug}")
            for lang, out in o.items():
                print(f"  {lang}: {out!r}")
    return len(failures) + diffs
