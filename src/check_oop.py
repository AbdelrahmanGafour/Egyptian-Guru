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

for q in quiz_slugs:
    if q not in lessons:
        err(f"quiz for unknown lesson '{q}'")

if errors:
    print("\n".join(errors))
    sys.exit(1)
print(f"OK: {len(lessons)} lessons, all sections, quizzes, 7 languages, challenges")
