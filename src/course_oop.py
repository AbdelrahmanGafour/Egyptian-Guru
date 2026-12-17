"""OOP course: 30 lessons, seven languages, a runnable example and a checked challenge in every lesson."""
import json, pathlib, re
from common import e, inline, paragraphs, points, markdown, level, parse_pages, art
from highlight import highlight
from visuals import icon, pick, scene, SCENES, POINT_ART, emblem
from course_patterns import diagram, LANGS, lang_icon

SRC = pathlib.Path(__file__).parent / "oop"
ID = "oop"
EX = json.loads((SRC / "examples.json").read_text(encoding="utf-8"))
TITLE = "OOP"
TITLE_AR = "OOP"
TITLE_SIDE = "OOP"
BLURB = "30 درس في البرمجة الكائنية: من أول class لحد SOLID، بالرسم وكود شغّال بـ 7 لغات، وتحدي بتجرّبه وتتأكد منه في الـ playground."
ICON = "box"
EXTRA_JS = "playground.js"

FAMILIES = {
    "classes": ("الـ Classes والـ Objects", "Classes & Objects", "أول خطوة: إزاي تعمل class وتطلّع منه objects، وتديه بيانات وسلوك وconstructor.",
                "ابدأ من هنا لو أول مرة تسمع عن الـ OOP. كل درس بيبني على اللي قبله."),
    "encap": ("التغليف وصلاحيات الوصول", "Encapsulation", "إزاي تحمي بيانات الـ object وتتحكم مين يشوفها ومين يعدّلها.",
              "ابدأ هنا بعد ما تعرف تعمل class وobject."),
    "inherit": ("الوراثة وتعدد الأشكال", "Inheritance & Polymorphism", "إزاي class يستعير من class تاني، ونفس النداء يتصرف بشكل مختلف حسب النوع.",
                "ابدأ هنا لما تحب تعيد استخدام الكود وتبطّل تكرار الـ if على النوع."),
    "abstract": ("التجريد والـ Interface", "Abstraction & Interfaces", "إزاي تعرض اللي الناس محتاجاه وتخبي التعقيد: abstract classes وinterfaces وenums.",
                 "ابدأ هنا بعد الوراثة، عشان تفهم العقود اللي الـ classes بتتفق عليها."),
    "relations": ("العلاقات والتصميم", "Design", "إزاي الـ objects بتتكلم مع بعض وإزاي تصمم كلاسات تتغير من غير وجع.",
                  "ابدأ هنا لما تحس إن الكود شغال بس تعديله بقى صعب، أو لما الكلاسات بدأت تتشابك."),
    "solid": ("مبادئ SOLID", "SOLID", "خمس قواعد بتخلي الكود سهل في التعديل والاختبار والتوسيع.",
              "ابدأ هنا بعد ما تخلّص الدروس اللي قبلها. كل مبدأ مشكلة حقيقية وحلها بكود قبل وبعد."),
}
SEQ = ("classes-objects attributes-methods constructors this-self static-members access-modifiers getters-setters encapsulation "
       "inheritance polymorphism overriding overloading abstraction abstract-classes interfaces enums relationships composition-over-inheritance "
       "dependency-injection exceptions generics immutability value-objects equality-copy oop-vs-functional srp ocp lsp isp dip").split()
LEARN = ["what-is", "thinking"]
TOOLS = ["playground", "glossary"]
TOOL_TITLES = {"playground": "Playground: جرّب أي كود", "glossary": "قاموس المصطلحات"}

_loaded = {}
for _file in sorted((SRC / "content").glob("*.txt")):
    if _file.stem in ("pages", "glossary") or _file.stem.startswith("guide"):
        continue  # a lesson file only holds lessons: the group of each lesson comes from its header
    for block in re.split(r"(?m)^@ ", _file.read_text(encoding="utf-8"))[1:]:
        head, *parts = re.split(r"(?m)^## (\w+)\n", block)
        slug, en, ar, family, lvl = [x.strip() for x in head.split("|")]
        _loaded[slug] = dict(slug=slug, en=en, ar=ar, family=family, level=int(lvl),
                             **{k: v.strip() for k, v in zip(parts[::2], parts[1::2])})
lessons = {s: _loaded[s] for s in SEQ if s in _loaded}  # the order of SEQ is the order of the course
pages = parse_pages(SRC / "content" / "pages.txt")
for _slug, _p in pages.items():
    if _p["scene"]:
        SCENES[f"{ID}/{_slug}.v"] = _p["scene"]
for _slug, _p in lessons.items():
    for _kind in "psa":
        SCENES[f"{ID}/{_slug}.{_kind}"] = _p[_kind]
LESSONS = list(lessons)
ORDER = ["index", *LEARN] + [x for f in FAMILIES for x in [f, *[s for s, p in lessons.items() if p["family"] == f]]] + TOOLS
GLOSSARY = parse_pages(SRC / "content" / "glossary.txt") if (SRC / "content" / "glossary.txt").exists() else {}


def sentences(line):
    """Split a paragraph into one short sentence per point (code spans in backticks stay whole)."""
    keep = []
    hold = re.sub(r"`[^`]*`", lambda m: keep.append(m.group()) or f"\x00{len(keep) - 1}\x00", line)
    return [re.sub(r"\x00(\d+)\x00", lambda m: keep[int(m.group(1))], x) for x in re.split(r"(?<=[.!؟?])\s+", hold.strip()) if x]


def prose(text):
    """Text as points: bullets for sentences and `- ` lines, a numbered list for `1.` lines, tables and headings as they are."""
    out, kind, items = [], None, []

    def flush():
        nonlocal kind, items
        if items:
            if kind == "ul":
                out.append('<ul class="bul">' + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>")
            else:
                out.append('<ol class="points steps">' + "".join(f"<li><span>{inline(i)}</span></li>" for i in items) + "</ol>")
        kind, items = None, []

    def add(k, item):
        nonlocal kind
        if kind != k:
            flush()
            kind = k
        items.append(item)

    table = []
    for line in text.strip().split("\n") + [""]:
        if line.startswith("|"):
            table.append(line)
            continue
        if table:
            flush()
            out.append(markdown("\n".join(table)))
            table = []
        line = line.rstrip()
        if not line:
            flush()
        elif line.startswith("## "):
            flush()
            out.append(f"<h2>{inline(line[3:])}</h2>")
        elif line.startswith("- "):
            add("ul", line[2:])
        elif re.match(r"\d+\. ", line):
            add("ol", re.sub(r"^\d+\. ", "", line))
        elif line.endswith(":"):
            flush()
            out.append(f'<p class="lead-in">{inline(line)}</p>')
        else:
            for sent in sentences(line):
                add("ul", sent)
    flush()
    return "".join(out)


GUIDE = {}  # slug -> [step]: each step has a title, explanation, a practice task and hints; its code is `slug#n` in code/guide_*.txt
for _file in sorted((SRC / "content").glob("guide*.txt")):
    for _block in re.split(r"(?m)^@ ", _file.read_text(encoding="utf-8"))[1:]:
        _slug, _, _body = _block.partition("\n")
        _steps = []
        for _chunk in re.split(r"(?m)^# ", _body)[1:]:
            _title, _, _rest = _chunk.partition("\n")
            _text, _task, _hints = [], "", []
            for _ln in _rest.split("\n"):
                if _ln.startswith("? "):
                    _task = _ln[2:]
                elif _ln.startswith("! "):
                    _hints = [h.strip() for h in _ln[2:].split("|")]
                else:
                    _text.append(_ln)
            _steps.append(dict(title=_title.strip(), text="\n".join(_text).strip(), task=_task, hints=_hints))
        GUIDE[_slug.strip()] = _steps


def emb(slug):
    return emblem(lessons[slug]["emblem"], lessons[slug]["family"], 96)


def title_of(slug):
    if slug in lessons:
        return lessons[slug]["en"]
    if slug in FAMILIES:
        return FAMILIES[slug][0]
    return TITLE_AR if slug == "index" else TOOL_TITLES.get(slug) or pages[slug]["title"]


def nav_groups():
    out = [("قبل ما تبدأ", "", [("index", "نظرة على الكورس", "")] + [(s, e(pages[s]["title"]), "") for s in LEARN])]
    for fam, (ar, *_) in FAMILIES.items():
        items = [(fam, "نظرة سريعة", "")] + [(s, f'<span dir="ltr">{e(p["en"])}</span>', p["ar"]) for s, p in lessons.items() if p["family"] == fam]
        out.append((ar, fam, items))
    out.append(("أدوات", "", [(s, e(TOOL_TITLES[s]), "") for s in TOOLS]))
    return out


def description(slug):
    return lessons[slug]["intent"] if slug in lessons else "كورس OOP بالمصري: من الـ class لحد SOLID، بكود شغّال بـ PHP و Python و JavaScript و TypeScript و Java و C# و C++ وplayground تجرّب فيه."


def search_entries():
    out = [dict(u=f"{ID}/{s}.html", t=p["en"], s=p["ar"], c=TITLE, k=" ".join([p["intent"], p["problem"], p["use"], p["walk"]])) for s, p in lessons.items()]
    out += [dict(u=f"{ID}/{s}.html", t=p["title"], s=p["lead"], c=TITLE, k=p["body"]) for s, p in pages.items()]
    out += [dict(u=f"{ID}/{s}.html", t=f[0], s=f[1], c=TITLE, k=f[2]) for s, f in FAMILIES.items()]
    return out


def cards(fam):
    return '<ol class="wall">' + "".join(
        f'<li><a href="{s}.html">{emb(s)}<b dir="ltr">{e(p["en"])}</b><span>{p["ar"]}</span><p>{inline(p["intent"])}</p></a></li>'
        for s, p in lessons.items() if p["family"] == fam) + "</ol>"


def code_block(slug, key=None):
    """Language tabs with the real output. A guide step passes its own key and gets no "try it" box (its practice follows)."""
    key = key or slug
    have = [(l, n) for l, n in LANGS if l in EX["code"][key]]
    out = ['<div class="code" data-tabs><div class="tabs" role="tablist" aria-label="لغة المثال">']
    for lang, label in have:
        out.append(f'<button role="tab" class="lang" data-lang="{lang}" data-tip="{label}" aria-label="{label}" aria-selected="{str(lang == "php").lower()}">{lang_icon(lang)}</button>')
    out.append('<button class="copy">Copy الكود</button></div>')
    for lang, _ in have:
        hidden = "" if lang == "php" else " hidden"
        out.append(f'<div role="tabpanel" data-lang="{lang}"{hidden}><pre dir="ltr" tabindex="0"><code>{highlight(EX["code"][key][lang], lang)}</code></pre>'
                   f'<p class="outlabel">الـ Output</p><pre class="out" dir="ltr"><code>{e(EX["out"][key][lang])}</code></pre></div>')
    out.append("</div>")
    if key != slug:
        return "".join(out)
    out.append('<details class="try"><summary>▶ جرّب الكود بنفسك: عدّل وشغّل</summary><div class="cbox" data-mode="example"></div></details>')
    return "".join(out)


def js_data(obj):
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


def step_practice(key, task, hints):
    data = dict(id=f"{ID}/{key}", expected=EX["out"][key]["python"], starter=EX["code"][key + "~st"], solution=EX["code"][key], hints=hints)
    return (f'<div class="challenge step-ex"><h4>جرّب إنت</h4>{prose(task)}<p class="expect-label">الـ output المطلوب</p>'
            f'<pre class="out" dir="ltr"><code>{e(data["expected"])}</code></pre>'
            f'<div class="cbox" data-mode="challenge"><script type="application/json" class="cdata">{js_data(data)}</script></div></div>')


def guide_block(sl):
    steps = GUIDE.get(sl)
    if not steps:
        return ""
    cards = "".join(
        f'<div class="gstep"><header><span class="gnum">{n}</span><h3>{inline(st["title"])}</h3><small>الخطوة {n} من {len(steps)}</small></header>'
        f'{prose(st["text"])}{code_block(sl, f"{sl}#{n}")}{step_practice(f"{sl}#{n}", st["task"], st["hints"])}</div>'
        for n, st in enumerate(steps, 1))
    return (f'<section id="guide"><h2>الدرس خطوة خطوة</h2><p class="hint">كل خطوة: اقرا الفكرة، شوف الكود وناتجه، وبعدين جرّب إنت وتأكد من إجابتك.</p>{cards}</section>')


def challenge_block(slug, p):
    st, ch = EX["code"].get(f"{slug}~st"), EX["code"].get(f"{slug}~ch")
    if not (st and ch):
        return ""
    data = dict(id=f"{ID}/{slug}", expected=EX["out"][f"{slug}~ch"]["python"], starter=st, solution=ch,
                hints=[h for h in p.get("hint", "").split("\n") if h])
    return (f'<section id="challenge" class="challenge"><h2>التحدي: كمّل الكود بإيدك</h2>{prose(p["challenge"])}'
            f'<p class="expect-label">الـ output المطلوب</p><pre class="out" dir="ltr"><code>{e(data["expected"])}</code></pre>'
            f'<div class="cbox" data-mode="challenge"><script type="application/json" class="cdata">{js_data(data)}</script></div></section>')


def compare_block(p):
    """Side-by-side OOP vs Functional card plus a step-by-step demo (both optional sections)."""
    if not p.get("compare"):
        return ""
    head, *rows = p["compare"].split("\n")
    (ia, a), (ib, b) = (x.strip().split(":") for x in head.split("|"))
    cells = "".join(f'<div class="vs-k">{inline(k)}</div><div class="vs-a">{inline(x)}</div><div class="vs-b">{inline(y)}</div>'
                    for k, x, y in (r.split(" :: ") for r in rows))
    demo = ""
    if p.get("demo") == "cart":
        demo = """<div class="vsdemo" data-step="0"><div class="vsd-bar"><button type="button" class="vsd-next">▶ الخطوة الجاية</button><button type="button" class="vsd-reset">من الأول</button><span class="vsd-step" aria-live="polite"></span></div><div class="vs">
<div class="vsd-col vs-a"><h4>OOP: <code>cart</code></h4><div class="vsd-box"><b>Cart</b><div class="vsd-row">items = <i class="chip">100</i><i class="chip new" data-from="1">50</i></div>
<div class="vsd-out" data-from="2"><code>cart.total()</code> ← <b>150</b></div></div>
<p class="vsd-say" data-at="0">عندنا object واحد بيشيل قايمة الأسعار.</p><p class="vsd-say" data-at="1">✎ <b>نفس الـ object</b> اتعدّل: الحالة اتغيّرت من جوه.</p><p class="vsd-say" data-at="2">بيحسب من الحالة اللي جواه، فالنتيجة بتعتمد على اللي حصل قبل كده.</p></div>
<div class="vsd-col vs-b"><h4>Functional: <code>prices</code></h4><div class="vsd-box"><div class="vsd-row" data-until="0">prices = <i class="chip">100</i></div><div class="vsd-row old" data-from="1">prices = <i class="chip">100</i> <small>🔒 زي ما هي</small></div>
<div class="vsd-row" data-from="1">prices2 = <i class="chip">100</i><i class="chip new">50</i> <small>✚ قايمة جديدة</small></div>
<div class="vsd-out" data-from="2"><code>total(prices2)</code> ← <b>150</b></div></div>
<p class="vsd-say" data-at="0">عندنا بيانات عادية ودالة بتاخدها.</p><p class="vsd-say" data-at="1">مفيش حاجة اتعدّلت: عملنا <b>نسخة جديدة</b> والأصلية فضلت.</p><p class="vsd-say" data-at="2">نفس المدخل يدّي نفس المخرج في أي وقت.</p></div></div></div>"""
    return (f'<section id="compare"><h2>الفرق بالرسمة</h2><div class="vs vs-table"><div class="vs-corner"></div>'
            f'<div class="vs-h vs-a">{icon(ia, size=30)}<b>{e(a)}</b></div><div class="vs-h vs-b">{icon(ib, size=30)}<b>{e(b)}</b></div>{cells}</div>'
            f'{"<h3>جرّبها خطوة خطوة</h3>" if demo else ""}{demo}</section>')


def lesson_page(p):
    sl, fam = p["slug"], p["family"]
    parts = "".join(f'<li>{art(f"{ID}/{sl}.parts", n, pick(a + " " + b, "parts"))}<span><b dir="ltr">{e(a)}</b>{inline(b)}</span></li>'
                    for n, (a, b) in enumerate((x.split(" :: ") for x in p["parts"].split("\n")), 1))
    related = "".join(f'<li><a href="{s}.html">{emb(s)}<b dir="ltr">{e(lessons[s]["en"])}</b></a><span>{inline(note)}</span></li>'
                      for s, note in (x.split(" :: ") for x in p["related"].split("\n")) if s in lessons)  # check_oop.py fails on unknown slugs
    toc = [("problem", "المشكلة"), ("solution", "الفكرة")] + ([("guide", "خطوة خطوة")] if p["slug"] in GUIDE else []) + ([("compare", "الفرق بالرسمة")] if p.get("compare") else []) + [("structure", "الـ Structure"), ("code", "الكود"), ("challenge", "التحدي"),
           ("when", "إمتى"), ("related", "دروس قريبة")]
    return f"""<article class="{fam}">
<header class="hero">{emblem(p['emblem'], fam, 132)}<div>
<h1 dir="ltr">{e(p['en'])}</h1><p class="ar">{p['ar']}</p>
<p class="lead">{inline(p['intent'])}</p>
<p class="meta"><a href="{fam}.html">{FAMILIES[fam][0]}</a>{level(p['level'])}</p>
</div></header>
<nav class="toc" aria-label="أقسام الصفحة">{''.join(f'<a href="#{a}">{b}</a>' for a, b in toc)}</nav>
<section id="problem"><h2>المشكلة</h2>{scene(f"{ID}/{sl}.p")}{prose(p["problem"])}</section>
<section id="solution"><h2>الفكرة</h2>{scene(f"{ID}/{sl}.s")}{prose(p["solution"])}
<aside>{scene(f"{ID}/{sl}.a")}{prose(p["analogy"])}</aside></section>
{compare_block(p)}
{guide_block(sl)}
<section id="structure"><h2>الـ Structure</h2><div class="figure" tabindex="0" dir="ltr">{diagram(p['diagram'], p['en'])}</div><p class="hint">اسحب الـ diagram يمين وشمال عشان تشوف الباقي.</p>
<h3>مين بيعمل إيه</h3><ul class="points parts">{parts}</ul>
<h3>تطبقها إزاي</h3>{points(p["steps"], "steps", "ol", key=f"{ID}/{sl}.steps")}</section>
<section id="code"><h2>الكود</h2>{code_block(sl)}<h3>الكود شغال إزاي</h3>{points(p["walk"], "walk", "ol", key=f"{ID}/{sl}.walk")}</section>
{challenge_block(sl, p)}
<section id="when"><h2>إمتى</h2>{points(p["use"], "use", "ul", key=f"{ID}/{sl}.use")}<h3>وتبعد عنها إمتى</h3>{points(p["avoid"], "avoid", "ul", key=f"{ID}/{sl}.avoid")}
<div class="trade"><div><h3>هتكسب إيه</h3>{points(p["pros"], "pros", "ul", key=f"{ID}/{sl}.pros")}</div><div><h3>خد بالك من إيه</h3>{points(p["cons"], "cons", "ul", key=f"{ID}/{sl}.cons")}</div></div></section>
<section id="related"><h2>دروس قريبة</h2><ul class="related">{related}</ul></section>
</article>"""


def playground_page():
    opts = "".join(f'<option value="{s}">{e(p["en"])}</option>' for s, p in lessons.items() if s in EX["code"])
    return (f'<article class="prose"><h1>Playground</h1><p class="lead">اكتب أي كود بأي لغة من الـ 7 وشغّله. ابدأ من مثال من الدروس أو من ملف فاضي.</p>'
            f'<p class="play-note">JavaScript بتشتغل في المتصفح من غير إنترنت. TypeScript و Python بتتحمّل أول مرة، وPHP و Java و C# و C++ بتشتغل على سيرفر خارجي، فمحتاجة إنترنت.</p>'
            f'<label class="pick">ابدأ من مثال: <select id="tpl"><option value="">كود فاضي</option>{opts}</select></label>'
            f'<div class="cbox" data-mode="free"></div>'
            f'<h2>اختصارات</h2><ul><li><kbd>Ctrl</kbd> + <kbd>Enter</kbd> بتشغّل الكود.</li><li><kbd>Tab</kbd> بتكتب مسافتين بدل ما تنقل الـ focus.</li><li>كودك بيتحفظ في المتصفح لكل لغة لوحدها.</li></ul></article>')


def glossary_page():
    rows = "\n".join(f"| `{k}` | {v['title']} | {v['lead']} |" for k, v in GLOSSARY.items())
    table = "| المصطلح | بالعربي | يعني إيه |\n" + rows
    return f'<article class="prose"><h1>قاموس المصطلحات</h1><p class="lead">كلمات الـ OOP بالإنجليزي، ومعناها بالمصري في جملة.</p>{markdown(table)}</article>'


def write_assets(out):
    """The playground page can start from any lesson example: ship them as a plain script (works from file:// too)."""
    data = {s: {l: c for l, c in langs.items()} for s, langs in EX["code"].items() if "~" not in s and "#" not in s}
    (out / "oop-examples.js").write_text("window.OOP_EX=" + js_data(data) + ";", encoding="utf-8")


def render(slug):
    if slug == "index":
        fams = "".join(
            f'<section class="band {fam}"><h2><a href="{fam}.html">{ar}</a><span dir="ltr">{en}</span></h2><p>{inline(lead)}</p>{cards(fam)}</section>'
            for fam, (ar, en, lead, _) in FAMILIES.items())
        return (f'<header class="course-head"><h1>OOP بالمصري: فكّر بالـ objects</h1><p class="lead">{BLURB}</p>'
                f'<p class="actions"><a class="button" href="what-is.html">ابدأ من الصفر</a><a class="button ghost" href="playground.html">افتح الـ Playground</a></p></header>{fams}'), "course", False
    if slug in FAMILIES:
        ar, en, lead, when = FAMILIES[slug]
        return f'<article class="{slug}"><h1>{ar}</h1><p class="lead">{inline(lead)}</p><p>{inline(when)}</p>{cards(slug)}</article>', "family", False
    if slug == "playground":
        return playground_page(), "playground", False
    if slug == "glossary":
        return glossary_page(), "", False
    if slug in pages:
        p = pages[slug]
        vis = scene(f"{ID}/{slug}.v") if p["scene"] else ""
        return f'<article class="prose"><h1>{p["title"]}</h1><p class="lead">{p["lead"]}</p>{vis}{prose(p["body"])}</article>', "", False
    return lesson_page(lessons[slug]), "lesson", True
