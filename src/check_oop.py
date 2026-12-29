"""Strict validation of the OOP course: python src/check_oop.py (exit 1 on problems)."""
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import course_oop as C  # noqa: E402
import visuals  # noqa: E402

ROOT = pathlib.Path(__file__).parent
LANGS = ["php", "python", "js", "ts", "java", "cs", "cpp"]
REQUIRED = ["intent", "emblem", "p", "problem", "s", "solution", "a", "analogy", "diagram",
            "parts", "steps", "walk", "use", "avoid", "pros", "cons", "challenge", "hint", "related"]
errors = []


def err(msg):
    errors.append(msg)


lessons = C.lessons
for _s in C._loaded:
    if _s not in lessons:
        err(f"{_s}: written but missing from SEQ in course_oop.py")
for _s, _L in lessons.items():
    if _L["family"] not in C.FAMILIES:
        err(f"{_s}: unknown group '{_L['family']}'")
ex = json.loads((ROOT / "oop" / "examples.json").read_text(encoding="utf8"))
outs = ex.get("out", ex)
quiz = (ROOT / "quizzes" / "oop.txt").read_text(encoding="utf8")
quiz_slugs = re.findall(r"^@ (\S+)", quiz, re.M)
code = {}
for f in (ROOT / "oop" / "code").glob("*.txt"):
    for m in re.finditer(r"^=== (\S+) (\w+)$", f.read_text(encoding="utf8"), re.M):
        code.setdefault(m.group(1), set()).add(m.group(2))

for slug, L in lessons.items():
    for k in REQUIRED:
        if not L.get(k):
            err(f"{slug}: missing section '{k}'")
    if slug not in quiz_slugs:
        err(f"{slug}: no quiz")
    else:
        body = quiz.split(f"@ {slug}\n", 1)[1].split("\n@ ", 1)[0]
        if body.count("\n? ") + body.startswith("? ") < 3:
            err(f"{slug}: fewer than 3 quiz questions")
    for key in (slug, slug + "~ch"):
        if code.get(key, set()) != set(LANGS):
            err(f"{key}: code languages {sorted(code.get(key, []))}")
        if key not in outs:
            err(f"{key}: no recorded output")
    if slug + "~st" not in ex["code"]:
        err(f"{slug}: no starter")
    steps = C.GUIDE.get(slug, [])
    if len(steps) < 3:
        err(f"{slug}: guide has {len(steps)} steps (need 3 or more)")
    for n, st in enumerate(steps, 1):
        if not (st["title"] and st["text"] and st["task"] and len(st["hints"]) >= 3):
            err(f"{slug}#{n}: guide step needs a title, text, a practice task and 3 hints")
        if "- " not in st["text"]:
            err(f"{slug}#{n}: guide step text has no bullet points")
        key = f"{slug}#{n}"
        if code.get(key, set()) != set(LANGS):
            err(f"{key}: code languages {sorted(code.get(key, []))}")
        if key not in outs:
            err(f"{key}: no recorded output")
        if key + "~st" not in ex["code"]:
            err(f"{key}: no starter")
    for key in code:
        if "#" in key and int(key.split("#")[1]) > len(steps) and key.split("#")[0] == slug:
            err(f"{key}: code without a matching guide step")
    for key in [slug] + [f"{slug}#{n}" for n in range(1, len(steps) + 1)]:
        tr = C.TRACES.get(key)
        if not tr:
            err(f"{key}: no line-by-line trace (run src/oop/make_traces.py)")
        elif key in outs and (tr["out"].strip() != outs[key]["python"].strip()
                              or max(s["l"] for s in tr["steps"]) > len(ex["code"][key]["python"].split("\n"))):
            err(f"{key}: trace is out of date (run src/oop/make_traces.py)")
    for r in L.get("related", "").split("\n"):
        s = r.split(" :: ")[0].strip()
        if s not in lessons:
            err(f"{slug}: related -> unknown '{s}'")
    for sc in ("p", "s", "a"):
        spec = (L.get(sc) or "").split(";;")[0]
        for part in re.split(r"[|,]", spec):
            m = re.match(r"\s*([a-z0-9_]+):", part)
            if m and m.group(1) not in visuals.ICONS:
                err(f"{slug}: unknown icon '{m.group(1)}' in {sc}")

# every lesson must read well in every language: no other language named, no marker left behind
ONLY = {"python": r"\bPython\b", "php": r"\bPHP\b", "js": r"\b(?:JavaScript|JS)\b", "ts": r"\b(?:TypeScript|TS)\b", "java": r"\bJava\b", "cs": r"C#", "cpp": r"C\+\+"}
QUIZ = __import__("common").parse_quiz(ROOT / "quizzes" / "oop.txt")
players = dict.fromkeys(LANGS, 0)
for slug, L in lessons.items():
    texts = [L[k] for k in REQUIRED if k not in ("emblem", "p", "s", "a", "diagram")] + [L.get("after", "")]
    for st in C.GUIDE.get(slug, []):
        texts += [st["title"], st["text"], st["task"], *st["hints"]]
    for it in QUIZ.get(slug, []):
        texts += [it["q"], it["right"], it["why"], *it["wrong"]]
    for lang in LANGS:
        said = "\n".join(map(C.words(slug, lang), texts))
        for other, rx in ONLY.items():
            if other != lang and (m := re.search(rf".*{rx}.*", said)):
                err(f"{slug} [{lang}] names another language: {m[0][:90]}")
        for bad in ("[[", "]]", "``") + (("`this", "`$this") if lang == "python" else ("`self.", "`self`")):
            if bad in said:
                err(f"{slug} [{lang}]: '{bad}' in the text: {next(x for x in said.split(chr(10)) if bad in x)[:90]}")
        for n, st in enumerate(C.GUIDE.get(slug, []), 1):
            if len(C.hint_sets(slug, st["hints"])[lang]) < 3:
                err(f"{slug}#{n} [{lang}]: fewer than 3 hints")
    for key in ex["code"]:
        if key in C.TRACES and re.split("#", key)[0] == slug:
            for lang in LANGS:
                players[lang] += bool(C.oop_langs.translate(C.TRACES[key], ex["code"][key]["python"], ex["code"][key][lang], lang))

for q in quiz_slugs:
    if q not in lessons:
        err(f"quiz for unknown lesson '{q}'")

if errors:
    print("\n".join(errors))
    sys.exit(1)
print(f"OK: {len(lessons)} lessons, all sections, quizzes, 7 languages, challenges, "
      f"{sum(len(v) for v in C.GUIDE.values())} guided steps\nplayers per language: " + ", ".join(f"{l} {n}" for l, n in players.items()) + f" of {len(C.TRACES)}")
