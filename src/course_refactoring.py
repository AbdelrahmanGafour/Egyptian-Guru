"""Refactoring course: 6 code smells and 8 techniques, every before/after run in PHP and Python."""
import json, pathlib, re
from common import e, inline, paragraphs, points, markdown, level, parse_pages
from highlight import highlight
from visuals import icon, pick, scene, SCENES

SRC = pathlib.Path(__file__).parent / "refactoring"
ID = "refactoring"
EX = json.loads((SRC / "examples.json").read_text())
TITLE = "Refactoring"
TITLE_AR = "Refactoring"
TITLE_SIDE = TITLE_AR
BLURB = "ريحة الكود الوحش وإزاي تظبطه: 14 درس، وكل مثال قبل وبعد بنفس الـ output بالظبط."
ICON = "scarab"

FAMILIES = {
    "smells": ("ريحة الكود", "Code Smells", "علامات بتقولك إن الكود محتاج تنضيف، حتى لو بيشتغل صح.",
               "ابدأ هنا لو بتقرا كود وحاسس إنه تقيل ومش عارف تسميه. هتتعلم تشوف المشكلة وتسميها."),
    "techniques": ("التقنيات", "Techniques", "خطوات محددة بتحوّل الكود الوحش لكود نضيف من غير ما تغير النتيجة.",
                   "ابدأ هنا لو عارف المشكلة وعايز تعرف تظبطها إزاي، خطوة بخطوة وبـ output ثابت."),
}
LEARN = ["what-is", "safely"]
TOOLS = ["catalog"]
ICON_FOR = dict(zip(
    "long-method duplicate-code magic-numbers long-parameter-list switch-statements feature-envy "
    "extract-method extract-variable replace-magic-number decompose-conditional guard-clauses "
    "introduce-parameter-object replace-conditional-polymorphism move-method".split(),
    "list copy question form scale eye gear key coin filter shield box puzzle truck".split()))

lessons = {}
for fam in FAMILIES:
    for block in re.split(r"(?m)^@ ", (SRC / "content" / f"{fam}.txt").read_text())[1:]:
        head, *parts = re.split(r"(?m)^## (\w+)\n", block)
        slug, en, ar, family, lvl = [x.strip() for x in head.split("|")]
        lessons[slug] = dict(slug=slug, en=en, ar=ar, family=family, level=int(lvl),
                             **{k: v.strip() for k, v in zip(parts[::2], parts[1::2])})
pages = parse_pages(SRC / "content" / "pages.txt")
for _slug, _p in pages.items():
    SCENES[f"{ID}/{_slug}.v"] = _p["scene"]
for _slug, _p in lessons.items():
    for _kind in "psa":
        SCENES[f"{ID}/{_slug}.{_kind}"] = _p[_kind]

LESSONS = list(lessons)
ORDER = ["index", *LEARN] + [x for f in FAMILIES for x in [f, *[s for s, p in lessons.items() if p["family"] == f]]] + TOOLS


def badge(slug, size=34):
    return f'<span class="badge">{icon(ICON_FOR.get(slug, "wrench"), size=size)}</span>'


def title_of(slug):
    if slug in lessons:
        return lessons[slug]["en"]
    if slug in FAMILIES:
        return FAMILIES[slug][0]
    return TITLE_AR if slug == "index" else pages[slug]["title"]


def nav_groups():
    out = [("قبل ما تبدأ", "", [("index", "نظرة على الكورس", "")] + [(s, e(pages[s]["title"]), "") for s in LEARN])]
    for fam, (ar, *_) in FAMILIES.items():
        items = [(fam, "نظرة سريعة", "")] + [(s, f'<span dir="ltr">{e(p["en"])}</span>', p["ar"]) for s, p in lessons.items() if p["family"] == fam]
        out.append((ar, fam, items))
    out.append(("مراجع سريعة", "", [(s, e(pages[s]["title"]), "") for s in TOOLS]))
    return out


def description(slug):
    return lessons[slug]["intent"] if slug in lessons else "كورس Refactoring بالمصري: ريحة الكود وتقنيات التنضيف، بكود قبل وبعد بنفس الـ output."


def search_entries():
    out = [dict(u=f"{ID}/{s}.html", t=p["en"], s=p["ar"], c=TITLE, k=" ".join([p["intent"], p["problem"], p["use"], p["walk"]])) for s, p in lessons.items()]
    out += [dict(u=f"{ID}/{s}.html", t=p["title"], s=p["lead"], c=TITLE, k=p["body"]) for s, p in pages.items()]
    out += [dict(u=f"{ID}/{s}.html", t=f[0], s=f[1], c=TITLE, k=f[2]) for s, f in FAMILIES.items()]
    return out


def cards(fam):
    return '<ol class="wall">' + "".join(
        f'<li><a href="{s}.html">{badge(s)}<b dir="ltr">{e(p["en"])}</b><span>{p["ar"]}</span><p>{inline(p["intent"])}</p></a></li>'
        for s, p in lessons.items() if p["family"] == fam) + "</ol>"


def code_block(slug, family):
    versions = EX["code"][slug]
    out = ['<div class="code" data-tabs><div class="tabs" role="tablist" aria-label="لغة المثال">']
    for lang, label in (("php", "PHP"), ("python", "Python")):
        out.append(f'<button role="tab" data-lang="{lang}" aria-selected="{str(lang == "php").lower()}">{label}</button>')
    out.append("</div>")
    for lang in ("php", "python"):
        hidden = "" if lang == "php" else " hidden"
        v = versions[lang]
        panes = [f'<div class="pane before"><p class="plabel"><b>{"الكود اللي ريحته وحشة" if "after" not in v else "قبل"}</b><button class="copy">Copy الكود</button></p>'
                 f'<pre dir="ltr" tabindex="0"><code>{highlight(v["before"], lang)}</code></pre></div>']
        if "after" in v:
            panes.append('<p class="step-arrow"><span>بعد التنضيف</span></p>')
            panes.append(f'<div class="pane after"><p class="plabel"><b>بعد</b><button class="copy">Copy الكود</button></p>'
                         f'<pre dir="ltr" tabindex="0"><code>{highlight(v["after"], lang)}</code></pre></div>')
        out.append(f'<div role="tabpanel" data-lang="{lang}"{hidden}><div class="ba-grid">{"".join(panes)}</div></div>')
    note = ('<p class="same">✓ شغّلنا الأربع نسخ (PHP و Python، قبل وبعد) والـ output واحد بالظبط</p>' if "after" in versions["php"]
            else '<p class="same">✓ شغّلنا النسختين (PHP و Python) والـ output واحد</p>')
    out.append(f'<p class="outlabel">الـ Output</p><pre class="out" dir="ltr"><code>{e(EX["out"][slug])}</code></pre>{note}</div>')
    return "".join(out)


def lesson_page(p):
    slug, fam = p["slug"], p["family"]
    smell = fam == "smells"
    parts = "".join(f'<li><span class="pi">{icon(pick(a + " " + b, "parts"), size=34)}</span><span><b><bdi>{e(a)}</bdi></b>{inline(b)}</span></li>'
                    for a, b in (x.split(" :: ") for x in p["parts"].split("\n")))
    related = []
    for line in p["related"].split("\n"):
        target, note = line.split(" :: ")
        if "/" in target:
            cid, name = target.split("/")
            import course_patterns
            related.append(f'<li><a href="../{cid}/{name}.html"><span class="badge">{icon("puzzle", size=28)}</span><b dir="ltr">{course_patterns.patterns[name]["en"]}</b></a><span>{inline(note)}</span></li>')
        else:
            related.append(f'<li><a href="{target}.html">{badge(target, 28)}<b dir="ltr">{e(lessons[target]["en"])}</b></a><span>{inline(note)}</span></li>')
    toc = [("problem", "المشكلة"), ("solution", "العلاج" if smell else "الحل"), ("code", "الكود"), ("how", "علامات" if smell else "تعملها إزاي"),
           ("when", "إمتى"), ("related", "دروس قريبة")]
    return f"""<article class="{fam}">
<header class="hero">{badge(slug, 84)}<div>
<h1 dir="ltr">{e(p['en'])}</h1><p class="ar">{p['ar']}</p>
<p class="lead">{inline(p['intent'])}</p>
<p class="meta"><a href="{fam}.html">{FAMILIES[fam][0]}</a>{level(p['level'])}</p>
</div></header>
<nav class="toc" aria-label="أقسام الصفحة">{''.join(f'<a href="#{a}">{b}</a>' for a, b in toc)}</nav>
<section id="problem"><h2>المشكلة</h2>{scene(f"{ID}/{slug}.p")}{paragraphs(p["problem"])}</section>
<section id="solution"><h2>{"العلاج" if smell else "الحل"}</h2>{scene(f"{ID}/{slug}.s")}{paragraphs(p["solution"])}
<aside>{scene(f"{ID}/{slug}.a")}{paragraphs(p["analogy"])}</aside></section>
<section id="code"><h2>{"الكود اللي ريحته وحشة" if smell else "قبل وبعد"}</h2>{code_block(slug, fam)}
<h3>{"إيه اللي بيعمل الريحة" if smell else "إيه اللي اتغير"}</h3>{points(p["walk"], "walk", "ol")}</section>
<section id="how"><h2>{"علامات تشوفها" if smell else "الأجزاء"}</h2><ul class="points parts">{parts}</ul>
<h3>{"تتعامل معاها إزاي" if smell else "تعملها إزاي"}</h3>{points(p["steps"], "steps", "ol")}</section>
<section id="when"><h2>إمتى</h2><div class="trade"><div><h3>{"اهتم بيها لما" if smell else "استخدمها لما"}</h3>{points(p["use"], "use")}</div>
<div><h3>{"سيبها لما" if smell else "متستخدمهاش لما"}</h3>{points(p["avoid"], "avoid")}</div></div></section>
<section id="related"><h2>دروس قريبة</h2><ul class="related">{"".join(related)}</ul></section>
</article>"""


def home_visual():
    before = ("return ($platform === 'ios' || $platform === 'android')\n"
              "    && $width < 768 && !$isTablet;")
    after = ("$isMobilePlatform = $platform === 'ios' || $platform === 'android';\n"
             "$isSmallScreen = $width < 768;\n"
             "return $isMobilePlatform && $isSmallScreen && !$isTablet;")
    return (f'<figure class="mini-ba"><div class="pane before"><p class="plabel"><b>قبل</b></p><pre dir="ltr"><code>{highlight(before, "php")}</code></pre></div>'
            f'<p class="step-arrow"><span>Extract Variable</span></p>'
            f'<div class="pane after"><p class="plabel"><b>بعد</b></p><pre dir="ltr"><code>{highlight(after, "php")}</code></pre></div>'
            f'<p class="same">✓ نفس الـ output بالظبط</p></figure>')


def render(slug):
    if slug == "index":
        fams = "".join(
            f'<section class="band {fam}"><h2><a href="{fam}.html">{ar}</a><span dir="ltr">{en}</span></h2><p>{inline(lead)}</p>{cards(fam)}</section>'
            for fam, (ar, en, lead, _) in FAMILIES.items())
        return (f'<header class="course-head"><h1>Refactoring بالمصري: نضّف الكود من غير ما تبوظه</h1><p class="lead">{BLURB}</p>'
                f'<p class="actions"><a class="button" href="what-is.html">ابدأ الكورس</a><a class="button ghost" href="catalog.html">خريطة الريحة والعلاج</a></p></header>{fams}'), "course", False
    if slug in FAMILIES:
        ar, en, lead, when = FAMILIES[slug]
        return f'<article class="{slug}"><h1>{ar}</h1><p class="lead">{inline(lead)}</p><p>{inline(when)}</p>{cards(slug)}</article>', "family", False
    if slug in pages:
        p = pages[slug]
        return f'<article class="prose smells"><h1>{p["title"]}</h1><p class="lead">{p["lead"]}</p>{scene(f"{ID}/{slug}.v")}{markdown(p["body"])}</article>', "", False
    return lesson_page(lessons[slug]), "lesson", True
