"""Design Patterns course: 22 patterns, diagrams, PHP / Python / JavaScript / TypeScript / Java examples."""
import json, math, pathlib, re
from common import e, inline, paragraphs, points, markdown, level, parse_pages, art
from highlight import highlight
from visuals import icon, pick, scene, SCENES, POINT_ART, emblem

SRC = pathlib.Path(__file__).parent / "patterns"
ID = "patterns"
EX = json.loads((SRC / "examples.json").read_text())
TITLE = "Design Patterns"
TITLE_AR = "Design Patterns"
TITLE_SIDE = TITLE_AR
BLURB = "22 pattern من بتوع الـ OOP: لكل واحد المشكلة والحل و diagram ومثال شغال بـ PHP و Python و JavaScript و TypeScript و Java."
ICON = "pyramid"

FAMILIES = {
    "creational": ("Creational Patterns", "Creational", "بتنظم طريقة عمل الـ objects، عشان كودك ميتربطش بـ classes معينة.",
                   "استخدمها لما الـ `new` المتبعتر في كل حتة يبقى عائق قدام التغيير: أنواع جديدة، أو عائلات products، أو objects تجهيزها صعب."),
    "structural": ("Structural Patterns", "Structural", "بتركّب الـ classes والـ objects في structures أكبر وتفضل flexible.",
                   "استخدمها عشان تربط أجزاء متصممتش تشتغل مع بعض، أو تبسط system متشعب، أو تضيف behavior من غير inheritance."),
    "behavioral": ("Behavioral Patterns", "Behavioral", "بتوزع المسؤوليات وتنظم الكلام بين الـ objects.",
                   "استخدمها لما الـ `if` تكبر جوه class واحد، أو الـ calls بين الـ objects تتشابك."),
}
LEARN = ["what-is", "history", "why", "criticism", "classification"]
TOOLS = ["guide", "glossary"]

# ---------- content ----------
patterns = {}
for fam in FAMILIES:
    for block in re.split(r"(?m)^@ ", (SRC / "content" / f"{fam}.txt").read_text())[1:]:
        head, *parts = re.split(r"(?m)^## (\w+)\n", block)
        slug, en, ar, family, lvl = [x.strip() for x in head.split("|")]
        patterns[slug] = dict(slug=slug, en=en, ar=ar, family=family, level=int(lvl),
                              **{k: v.strip() for k, v in zip(parts[::2], parts[1::2])})

pages = parse_pages(SRC / "content" / "pages.txt")
for line in (SRC / "content" / "scenes.txt").read_text().splitlines():
    if line.strip():
        key, spec = line.split(" = ", 1)
        SCENES[f"{ID}/{key}"] = spec
for line in (SRC / "content" / "point_art.txt").read_text(encoding="utf-8").splitlines():
    if line.strip():
        key, spec = line.split(" = ", 1)
        POINT_ART[f"{ID}/{key}"] = spec
EMBLEMS = {}
for line in (SRC / "content" / "emblems.txt").read_text(encoding="utf-8").splitlines():
    if line.strip():
        key, spec = line.split(" = ", 1)
        EMBLEMS[key] = spec


# ---------- tiles: each pattern gets its own star polygon ----------
def tile(slug, size=72):
    i = list(patterns).index(slug)
    fam = patterns[slug]["family"]
    idx = [s for s, p in patterns.items() if p["family"] == fam].index(slug)
    n = {"creational": [5, 6, 8, 10, 12], "structural": [6, 8, 9, 10, 12, 14, 16],
         "behavioral": [7, 8, 9, 10, 11, 12, 13, 14, 15, 16]}[fam][idx]

    def pts(r, count, turn=0):
        return [(50 + r * math.cos(2 * math.pi * k / count - math.pi / 2 + turn),
                 50 + r * math.sin(2 * math.pi * k / count - math.pi / 2 + turn)) for k in range(count)]

    def path(points):
        return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in points) + "Z"

    outer, inner = pts(44, n), pts(44 * (0.52 + 0.06 * (i % 3)), n, math.pi / n)
    star = [p for pair in zip(outer, inner) for p in pair]
    return (f'<svg class="tile {fam}" viewBox="0 0 100 100" width="{size}" height="{size}" aria-hidden="true">'
            f'<path class="fill" d="{path(star)}"/><path class="line" d="{path(pts(44, n, math.pi / n))}"/>'
            f'<path class="core" d="{path(pts(15, n))}"/></svg>')


# ---------- class diagrams ----------
def diagram(spec, title):
    nodes, edges = {}, []
    for line in spec.split("\n"):
        t = line.split(" ")
        if t[0] == "edge":
            edges.append(t[1:])
        elif t[0] == "node":
            _, key, col, row, kind, name = t[:6]
            members = " ".join(t[6:]).split(";") if len(t) > 6 else []
            nodes[key] = dict(col=float(col), row=int(row), kind=kind, name=name, members=members)
    W, GAP, VGAP = 208, 44, 70
    heights = {}
    for n in nodes.values():
        n["h"] = (50 if n["kind"] != "c" else 38) + (len(n["members"]) * 19 + 10 if n["members"] else 0)
        heights[n["row"]] = max(heights.get(n["row"], 0), n["h"])
    top, y = {}, 14
    for r in sorted(heights):
        top[r], y = y, y + heights[r] + VGAP
    for n in nodes.values():
        n["x"], n["y"] = 14 + n["col"] * (W + GAP), top[n["row"]]
    width = max(n["x"] for n in nodes.values()) + W + 14
    height = y - VGAP + 14

    def anchor(a, b):
        cx, cy = a["x"] + W / 2, a["y"] + a["h"] / 2
        dx, dy = b["x"] + W / 2 - cx, b["y"] + b["h"] / 2 - cy
        s = min((W / 2) / abs(dx) if dx else 1e9, (a["h"] / 2) / abs(dy) if dy else 1e9)
        return cx + dx * s, cy + dy * s

    svg = [f'<svg class="diagram" viewBox="0 0 {width:.0f} {height:.0f}" style="max-width:{width:.0f}px" role="img" aria-label="Class diagram: {e(title)}">']
    for a, b, kind, *elbow in edges:
        if elbow:  # "has" drawn as a right angle: up from a, then across into b
            A, B = nodes[a], nodes[b]
            x1, y1 = A["x"] + W / 2, A["y"]
            x2, y2 = B["x"] + W, B["y"] + B["h"] / 2
            svg.append(f'<polyline class="edge" points="{x1},{y1} {x1},{y2} {x2},{y2}"/>')
            svg.append(f'<polygon class="head solid" points="{x1},{y1} {x1+5},{y1-8} {x1},{y1-16} {x1-5},{y1-8}"/>')
            svg.append(f'<polyline class="edge" points="{x2+10},{y2-6} {x2},{y2} {x2+10},{y2+6}"/>')
            continue
        x1, y1 = anchor(nodes[a], nodes[b])
        x2, y2 = anchor(nodes[b], nodes[a])
        ang = math.atan2(y2 - y1, x2 - x1)
        def at(back, side, x=x2, y=y2, t=ang):
            return f"{x - back * math.cos(t) - side * math.sin(t):.1f},{y - back * math.sin(t) + side * math.cos(t):.1f}"

        dashed = " dashed" if kind in ("impl", "use") else ""
        svg.append(f'<line class="edge{dashed}" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"/>')
        if kind in ("inh", "impl"):
            svg.append(f'<polygon class="head hollow" points="{at(0,0)} {at(13,7)} {at(13,-7)}"/>')
        elif kind == "use":
            svg.append(f'<polyline class="edge" points="{at(10,6)} {at(0,0)} {at(10,-6)}"/>')
        else:
            back = ang + math.pi
            def d(k, s):
                return f"{x1 + k * math.cos(ang) - s * math.sin(ang):.1f},{y1 + k * math.sin(ang) + s * math.cos(ang):.1f}"
            svg.append(f'<polygon class="head solid" points="{d(0,0)} {d(8,5)} {d(16,0)} {d(8,-5)}"/>')
            svg.append(f'<polyline class="edge" points="{at(10,6)} {at(0,0)} {at(10,-6)}"/>')
    for n in nodes.values():
        x, y, h, mid = n["x"], n["y"], n["h"], n["x"] + W / 2
        svg.append(f'<rect class="box k-{n["kind"]}" x="{x}" y="{y}" width="{W}" height="{h}" rx="3"/>')
        ty = y + 24
        if n["kind"] != "c":
            label = "«interface»" if n["kind"] == "i" else "«abstract»"
            svg.append(f'<text class="stereo" x="{mid}" y="{y + 17}">{label}</text>')
            ty = y + 36
        svg.append(f'<text class="name" x="{mid}" y="{ty}">{e(n["name"])}</text>')
        if n["members"]:
            svg.append(f'<line class="rule" x1="{x}" y1="{ty + 11}" x2="{x + W}" y2="{ty + 11}"/>')
            for k, m in enumerate(n["members"]):
                svg.append(f'<text class="member" x="{x + 12}" y="{ty + 30 + k * 19}">{e(m)}</text>')
    svg.append("</svg>")
    return "".join(svg)


# ---------- syntax tabs, cards, pages ----------
def cards(fam):
    return '<ul class="wall">' + "".join(
        f'<li><a href="{s}.html">{emblem(EMBLEMS[s], p["family"], 96)}<b dir="ltr">{p["en"]}</b><span>{p["ar"]}</span><p>{inline(p["intent"])}</p></a></li>'
        for s, p in patterns.items() if p["family"] == fam) + "</ul>"


LANGS = (("php", "PHP"), ("python", "Python"), ("js", "JavaScript"), ("ts", "TypeScript"), ("java", "Java"))

# simple original language badges on a 48x48 grid
_T = 'font-family="Baloo,sans-serif" font-weight="700" text-anchor="middle"'
LANG_ICON = {
    "php": '<ellipse cx="24" cy="24" rx="21" ry="13" fill="#7a86b8"/>'
           f'<text x="24" y="29" font-size="15" fill="#fff" {_T}>php</text>',
    "python": '<path d="M24 5c-8 0-8 3-8 6v4h9v2H12c-4 0-7 3-7 9s3 9 7 9h3v-5c0-3 3-6 6-6h8c3 0 5-2 5-5v-9c0-4-4-5-10-5z" fill="#3b78b0"/>'
              '<path d="M24 43c8 0 8-3 8-6v-4h-9v-2h13c4 0 7-3 7-9s-3-9-7-9h-3v5c0 3-3 6-6 6h-8c-3 0-5 2-5 5v9c0 4 4 5 10 5z" fill="#f2c94c"/>'
              '<circle cx="19" cy="10" r="1.6" fill="#fff"/><circle cx="29" cy="38" r="1.6" fill="#fff"/>',
    "js": '<rect x="5" y="5" width="38" height="38" rx="5" fill="#f4d03f"/>'
          f'<text x="32" y="38" font-size="19" fill="#2b2b2b" {_T}>JS</text>',
    "ts": '<rect x="5" y="5" width="38" height="38" rx="5" fill="#3178c6"/>'
          f'<text x="32" y="38" font-size="19" fill="#fff" {_T}>TS</text>',
    "java": '<path d="M13 21h20v10c0 6-4 10-10 10s-10-4-10-10z" fill="#e0603f"/>'
            '<path d="M33 24h3c4 0 4 8 0 8h-3" fill="none" stroke="#e0603f" stroke-width="3" stroke-linecap="round"/>'
            '<path d="M18 5c-3 4 3 5 0 10M25 5c-3 4 3 5 0 10M32 7c-2 3 2 4 0 8" fill="none" stroke="#5382a1" stroke-width="2.6" stroke-linecap="round"/>'
            '<path d="M10 44h26" stroke="#5382a1" stroke-width="3" stroke-linecap="round"/>',
}


def lang_icon(lang):
    return f'<svg viewBox="0 0 48 48" width="30" height="30" aria-hidden="true">{LANG_ICON[lang]}</svg>'


def code_block(slug):
    have = [(l, n) for l, n in LANGS if l in EX["code"][slug]]
    out = ['<div class="code" data-tabs><div class="tabs" role="tablist" aria-label="لغة المثال">']
    for lang, label in have:
        out.append(f'<button role="tab" class="lang" data-lang="{lang}" data-tip="{label}" aria-label="{label}" aria-selected="{str(lang == "php").lower()}">{lang_icon(lang)}</button>')
    out.append('<button class="copy">Copy الكود</button></div>')
    for lang, _ in have:
        hidden = "" if lang == "php" else " hidden"
        out.append(f'<div role="tabpanel" data-lang="{lang}"{hidden}><pre dir="ltr" tabindex="0"><code>{highlight(EX["code"][slug][lang], lang)}</code></pre>'
                   f'<p class="outlabel">الـ Output</p><pre class="out" dir="ltr"><code>{e(EX["out"][slug][lang])}</code></pre></div>')
    out.append("</div>")
    return "".join(out)


def pattern_page(p):
    fam_ar = FAMILIES[p["family"]][0]
    sl = p["slug"]
    parts = "".join(f'<li>{art(f"{ID}/{sl}.parts", n, pick(a, "parts"))}<span><b dir="ltr">{e(a)}</b>{inline(b)}</span></li>' for n, (a, b) in enumerate((x.split(" :: ") for x in p["parts"].split("\n")), 1))
    related = "".join(
        f'<li><a href="{s}.html">{emblem(EMBLEMS[s], patterns[s]["family"], 48)}<b dir="ltr">{patterns[s]["en"]}</b></a><span>{inline(note)}</span></li>'
        for s, note in (x.split(" :: ") for x in p["related"].split("\n")))
    toc = [("problem", "المشكلة"), ("solution", "الحل"), ("structure", "الـ Structure"), ("code", "الكود"), ("when", "تستخدمه إمتى"), ("related", "Patterns قريبة")]
    main = f"""<article class="{p['family']}">
<header class="hero">{emblem(EMBLEMS[p['slug']], p['family'], 132)}<div>
<h1 dir="ltr">{p['en']}</h1><p class="ar">{p['ar']}</p>
<p class="lead">{inline(p['intent'])}</p>
<p class="meta"><a href="{p['family']}.html">{fam_ar}</a>{level(p['level'])}</p>
</div></header>
<nav class="toc" aria-label="أقسام الصفحة">{''.join(f'<a href="#{a}">{b}</a>' for a, b in toc)}</nav>
<section id="problem"><h2>المشكلة</h2>{scene(f"{ID}/{p['slug']}.p")}{paragraphs(p["problem"])}</section>
<section id="solution"><h2>الحل</h2>{scene(f"{ID}/{p['slug']}.s")}{paragraphs(p["solution"])}
<aside>{scene(f"{ID}/{p['slug']}.a")}{paragraphs(p["analogy"])}</aside></section>
<section id="structure"><h2>الـ Structure</h2><div class="figure" tabindex="0" dir="ltr">{diagram(p['diagram'], p['en'])}</div><p class="hint">اسحب الـ diagram يمين وشمال عشان تشوف الباقي.</p>
<h3>مين بيعمل إيه</h3><ul class="points parts">{parts}</ul>
<h3>تطبقه إزاي</h3>{points(p["steps"], "steps", "ol", key=f"{ID}/{sl}.steps")}</section>
<section id="code"><h2>الكود</h2>{code_block(p['slug'])}<h3>الكود شغال إزاي</h3>{points(p["walk"], "walk", "ol", key=f"{ID}/{sl}.walk")}</section>
<section id="when"><h2>تستخدمه إمتى</h2>{points(p["use"], "use", "ul", key=f"{ID}/{sl}.use")}<h3>وتبعد عنه إمتى</h3>{points(p["avoid"], "avoid", "ul", key=f"{ID}/{sl}.avoid")}
<div class="trade"><div><h3>هتكسب إيه</h3>{points(p["pros"], "pros", "ul", key=f"{ID}/{sl}.pros")}</div><div><h3>هتدفع إيه</h3>{points(p["cons"], "cons", "ul", key=f"{ID}/{sl}.cons")}</div></div></section>
<section id="related"><h2>Patterns قريبة</h2><ul class="related">{related}</ul></section>
</article>"""
    return main


# ---------- course structure ----------
ORDER = ["index", *LEARN] + [x for f in FAMILIES for x in [f, *[s for s, p in patterns.items() if p["family"] == f]]] + TOOLS
LESSONS = list(patterns)


def title_of(slug):
    if slug in patterns:
        return patterns[slug]["en"]
    if slug in FAMILIES:
        return FAMILIES[slug][0]
    return TITLE_AR if slug == "index" else pages[slug]["title"]


def nav_groups():
    """[(heading, family-class, [(slug, label-html, small)])] for the sidebar."""
    out = [("قبل ما تبدأ", "", [("index", "نظرة على الكورس", "")] + [(s, e(pages[s]["title"]), "") for s in LEARN])]
    for fam, (ar, *_) in FAMILIES.items():
        items = [(fam, "نظرة سريعة", "")] + [(s, f'<span dir="ltr">{p["en"]}</span>', p["ar"]) for s, p in patterns.items() if p["family"] == fam]
        out.append((ar, fam, items))
    out.append(("مراجع سريعة", "", [(s, e(pages[s]["title"]), "") for s in TOOLS]))
    return out


def description(slug):
    return patterns[slug]["intent"] if slug in patterns else "شرح الـ Design Patterns بالمصري بأمثلة PHP و Python و JavaScript و TypeScript و Java."


def search_entries():
    index = []
    for s, p in patterns.items():
        index.append(dict(u=f"{ID}/{s}.html", t=p["en"], s=p["ar"], c=TITLE, k=" ".join([p["intent"], p["problem"], p["use"], p["walk"]])))
    for s, p in pages.items():
        index.append(dict(u=f"{ID}/{s}.html", t=p["title"], s=p["lead"], c=TITLE, k=p["body"]))
    for s, f in FAMILIES.items():
        index.append(dict(u=f"{ID}/{s}.html", t=f[0], s=f[1], c=TITLE, k=f[2]))
    return index


def hero_mosaic():
    return '<div class="mosaic">' + "".join("<div>" + "".join(
        f'<a href="{ID}/{s}.html" title="{p["en"]}" aria-label="{p["en"]}">{emblem(EMBLEMS[s], p["family"], 68)}</a>'
        for s, p in patterns.items() if p["family"] == fam) + "</div>" for fam in FAMILIES) + "</div>"


def render(slug):
    """-> (main html, body class, quiz-able?)"""
    if slug == "index":
        fams = "".join(
            f'<section class="band {fam}"><h2><a href="{fam}.html" dir="ltr">{ar}</a></h2><p>{inline(lead)}</p>{cards(fam)}</section>'
            for fam, (ar, en, lead, _) in FAMILIES.items())
        return (f'<header class="course-head"><h1>الـ Design Patterns بالمصري، ومن أول المشكلة</h1><p class="lead">{BLURB}</p>'
                f'<p class="actions"><a class="button" href="what-is.html">ابدأ من الصفر</a><a class="button ghost" href="guide.html">اختار pattern لمشكلتك</a></p></header>{fams}'), "course", False
    if slug in FAMILIES:
        ar, en, lead, when = FAMILIES[slug]
        return f'<article class="{slug}"><h1 dir="ltr" style="text-align:right">{ar}</h1><p class="lead">{inline(lead)}</p><p>{inline(when)}</p>{cards(slug)}</article>', "family", False
    if slug in pages:
        p = pages[slug]
        return f'<article class="prose"><h1>{p["title"]}</h1><p class="lead">{p["lead"]}</p>{scene(f"{ID}/{slug}.v")}{markdown(p["body"])}</article>', "", False
    return pattern_page(patterns[slug]), "pattern", True
