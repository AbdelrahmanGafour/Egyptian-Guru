"""Build Egyptian Guru: one static site, four courses, shared sidebar, quizzes and progress."""
import hashlib, json, os, pathlib, re, shutil, sys, tarfile
from common import e, inline, parse_quiz, quiz_block, done_block
from visuals import icon, number_figures, scene, SCENES

SRC = pathlib.Path(__file__).parent
ROOT = SRC.parent
PREVIEW = "--preview" in sys.argv or bool(os.environ.get("PREVIEW"))  # build into preview/ with the unpublished courses
OUT = ROOT / ("preview" if PREVIEW else "site")
SITE = "Egyptian Guru"

import course_patterns, course_sql
COURSES = [course_patterns, course_sql]
try:
    import course_refactoring
    COURSES.append(course_refactoring)
except ModuleNotFoundError:
    pass
PUBLISH_OOP = True  # False takes the OOP course off the site; its source stays in src/oop
if PUBLISH_OOP or PREVIEW:
    import course_oop
    COURSES.insert(0, course_oop)  # the foundation comes first
BY_ID = {c.ID: c for c in COURSES}
COLORS = {"patterns": "#2b4a9b", "sql": "#2f7d32", "refactoring": "#c2410c", "oop": "#6b3fa0"}

QUIZ = {c.ID: parse_quiz(SRC / "quizzes" / f"{c.ID}.txt") for c in COURSES}
ALL_LESSONS = [f"{c.ID}/{s}" for c in COURSES for s in c.LESSONS]
GLOBAL = [(c.ID, s) for c in COURSES for s in c.ORDER]


def path_of(cid, slug):
    return "index.html" if cid is None else f"{cid}/{slug}.html"


def nav(cid, slug, base):
    def link(c, s, label, small="", lesson=False):
        cur = ' aria-current="page"' if (c.ID, s) == (cid, slug) else ""
        data = f' data-id="{c.ID}/{s}"' if lesson else ""
        extra = f"<small>{small}</small>" if small else ""
        return f'<li><a href="{base}{c.ID}/{s}.html"{data}{cur}>{label}{extra}</a></li>'

    top = [f'<li><a href="{base}index.html"{" aria-current=page" if cid is None else ""}>الرئيسية</a></li>']
    out = ["<ul>" + "".join(top) + "</ul>"]
    for c in COURSES:
        is_cur = c.ID == cid
        body = []
        for heading, fam, items in c.nav_groups():
            body.append(f'<h2 class="{fam}">{heading}</h2><ul class="{fam}">')
            body += [link(c, s, label, small, lesson=s in c.LESSONS) for s, label, small in items]
            body.append("</ul>")
        out.append(f'<details class="course c-{c.ID}"{" open" if is_cur else ""}><summary>'
                   f'<span class="ci">{icon(c.ICON, size=26)}</span><b dir="ltr">{c.TITLE_SIDE}</b>'
                   f'<small class="prog" data-course="{c.ID}" data-total="{len(c.LESSONS)}"></small></summary>{"".join(body)}</details>')
    return "".join(out)


def layout(cid, slug, title, main, cls="", desc=""):
    main = number_figures(main)
    base = "" if cid is None else "../"
    i = GLOBAL.index((cid, slug)) if cid else -1
    pager = ""
    if cid:
        pager = '<nav class="pager" aria-label="التنقل بين الصفحات">'
        if i > 0:
            pc, ps = GLOBAL[i - 1]
            tag = "" if pc == cid else f" ({BY_ID[pc].TITLE_AR})"
            pager += f'<a rel="prev" href="{base}{pc}/{ps}.html"><small>السابق{e(tag)}</small><span>{e(BY_ID[pc].title_of(ps))}</span></a>'
        if i < len(GLOBAL) - 1:
            nc, ns = GLOBAL[i + 1]
            tag = "" if nc == cid else f" ({BY_ID[nc].TITLE_AR})"
            pager += f'<a rel="next" href="{base}{nc}/{ns}.html"><small>التالي{e(tag)}</small><span>{e(BY_ID[nc].title_of(ns))}</span></a>'
        pager += "</nav>"
    full = SITE + ": تعلّم البرمجة بالمصري" if cid is None else (f"{BY_ID[cid].TITLE_AR}" if slug == "index" else f"{title} | {BY_ID[cid].TITLE_AR} | {SITE}")
    page_id = "" if cid is None else f"{cid}/{slug}"
    extra_js = "".join(f'<script src="{base}assets/{js}"></script>\n' for js in getattr(BY_ID.get(cid), "EXTRA_JS", []))
    return versioned(f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full)}</title>
<meta name="description" content="{e(desc or 'شرح Design Patterns و SQL و Refactoring بالمصري، برسومات وأمثلة شغالة واختبارات.')}">
<link rel="icon" type="image/png" href="{base}assets/logo.png">
<link rel="stylesheet" href="{base}assets/style.css">
<script src="{base}assets/theme.js"></script>
<script src="{base}assets/highlight.js"></script>
</head>
<body class="{cls} {'c-' + cid if cid else ''}" data-base="{base}" data-page="{page_id}">
<a class="skip" href="#main">روح للمحتوى</a>
<div class="shell">
<nav id="side" aria-label="المحتويات">
<a class="brand" href="{base}index.html" aria-label="Egyptian Guru"><img src="{base}assets/logo.png" alt="Egyptian Guru" width="200" height="277"></a>
<div class="side-scroll">{nav(cid, slug, base)}</div>
</nav>
<div class="content">
<header class="top">
<button id="menu" aria-expanded="false" aria-controls="side">المنيو</button>
<a class="brand brand-m" href="{base}index.html"><img src="{base}assets/logo.png" alt="" width="38" height="52"><span>Egyptian Guru</span></a>
<div class="search"><input id="q" type="search" placeholder="دوّر" aria-label="بحث" autocomplete="off"><ul id="results" hidden></ul></div>
<button id="theme" aria-label="Dark mode"></button>
</header>
<main id="main">{main}{pager}</main>
</div>
</div>
<div id="scrim" hidden></div>
<script src="{base}assets/search.js"></script>
<script src="{base}assets/meta.js"></script>
<script src="{base}assets/app.js"></script>
{extra_js}</body>
</html>
""")


def versioned(text):
    """Add ?v=<content hash> to asset links: a changed file gets a new address, so no cache can serve the old copy."""
    def tag(m):
        data = (OUT / m[1]).read_bytes().replace(b"\r\n", b"\n")  # same hash whatever line endings the system writes
        return f"{m[0]}?v={hashlib.sha256(data).hexdigest()[:10]}"
    return re.sub(r"\b(assets/[\w./-]+\.(?:css|js|png|svg))\b(?!\?)", tag, text)


def assets():
    a = OUT / "assets"
    (a / "fonts").mkdir(parents=True, exist_ok=True)
    wanted = {
        "fontsource-baloo-bhaijaan-2": [f"{sub}-{w}" for sub in ("arabic", "latin") for w in (400, 600, 700)],
        "fontsource-jetbrains-mono": ["latin-400", "latin-600"],
    }
    faces = []
    names = {"fontsource-baloo-bhaijaan-2": "Baloo", "fontsource-jetbrains-mono": "JetMono"}
    ranges = {"arabic": "U+0600-06FF,U+0750-077F,U+08A0-08FF,U+FB50-FDFF,U+FE70-FEFF,U+200C-200F", "latin": "U+0000-00FF,U+2000-206F,U+20AC,U+2122"}
    for pkg, variants in wanted.items():
        with tarfile.open(next((ROOT / "fonts").glob(pkg + "-*.tgz"))) as tar:
            short = pkg.replace("fontsource-", "")
            for v in variants:
                fname = f"{short}-{v}-normal.woff2"
                (a / "fonts" / fname).write_bytes(tar.extractfile(f"package/files/{fname}").read())
                subset, weight = v.rsplit("-", 1)
                faces.append(f"@font-face{{font-family:'{names[pkg]}';src:url(fonts/{fname}) format('woff2');font-weight:{weight};font-display:swap;unicode-range:{ranges[subset]}}}")
            (a / "fonts" / f"LICENSE-{short}.txt").write_bytes(tar.extractfile("package/LICENSE").read())
    (a / "style.css").write_text("\n".join(faces) + "\n" + (SRC / "style.css").read_text())
    (a / "icon.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="7" fill="#132238"/>'
                                '<path d="M12 9l-6 7 6 7M20 9l6 7-6 7" fill="none" stroke="#ffd45c" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>')
    for f in ["theme.js", "highlight.js", "app.js"] + [js for c in COURSES for js in getattr(c, "EXTRA_JS", [])]:
        shutil.copy(SRC / f, a / f)
    for c in COURSES:
        if hasattr(c, "write_assets"):
            c.write_assets(a)
    index = []
    for c in COURSES:
        index += c.search_entries()
    (a / "search.js").write_text("window.SEARCH=" + json.dumps(index, ensure_ascii=False) + ";")
    (a / "meta.js").write_text("window.LESSONS=" + json.dumps(ALL_LESSONS) + ";window.TITLES=" + json.dumps(
        {f"{c.ID}/{s}": c.title_of(s) for c in COURSES for s in c.LESSONS}, ensure_ascii=False) + ";")
    if (SRC / "sql" / "practice.sql").exists():
        (OUT / "sql").mkdir(exist_ok=True)
        shutil.copy(SRC / "sql" / "practice.sql", OUT / "sql" / "practice.sql")
    for extra in (SRC / "assets").glob("*") if (SRC / "assets").exists() else []:
        if extra.is_dir():
            shutil.copytree(extra, a / extra.name, dirs_exist_ok=True)
        else:
            shutil.copy(extra, a / extra.name)


def home():
    import home_page
    return home_page.render(COURSES, ALL_LESSONS)


def build():
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir()
    assets()
    app = OUT / "assets" / "app.js"  # it loads the SQL engine itself
    app.write_text(versioned(app.read_text(encoding="utf-8")), encoding="utf-8")
    (OUT / "index.html").write_text(layout(None, "index", SITE, home(), "home"))
    count = 1
    for c in COURSES:
        (OUT / c.ID).mkdir(exist_ok=True)
        for slug in c.ORDER + [x for x in getattr(c, "EXTRA", [])]:
            main, cls, lesson = c.render(slug)
            if lesson:
                end = "<!--quiz-->" if "<!--quiz-->" in main else "</article>"
                main = main.replace(end, quiz_block(c.ID, slug, QUIZ[c.ID].get(slug, []), c.quiz_text(slug) if hasattr(c, "quiz_text") else inline) + done_block(c.ID, slug) + ("" if end == "<!--quiz-->" else end))
            (OUT / c.ID / f"{slug}.html").write_text(layout(c.ID, slug, c.title_of(slug), main, cls, c.description(slug)))
            count += 1
    print(count, "pages,", len(SCENES), "scenes")
    missing = [l for l in ALL_LESSONS if not QUIZ[l.split("/")[0]].get(l.split("/")[1])]
    if missing:
        print("no quiz for", len(missing), "lessons")


if __name__ == "__main__":
    build()
