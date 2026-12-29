"""OOP course: 30 lessons, seven languages, a runnable example and a checked challenge in every lesson."""
import json, pathlib, re
from common import e, inline, paragraphs, points, markdown, level, parse_pages, art
from highlight import highlight
from visuals import icon, scene, SCENES, POINT_ART, emblem
from course_patterns import diagram, LANGS, lang_icon
import oop_langs

SRC = pathlib.Path(__file__).parent / "oop"
ID = "oop"
EX = json.loads((SRC / "examples.json").read_text(encoding="utf-8"))
TRACES = json.loads((SRC / "traces.json").read_text(encoding="utf-8"))  # written by oop/make_traces.py
TITLE = "OOP"
TITLE_AR = "OOP"
TITLE_SIDE = "OOP"
BLURB = "30 درس في البرمجة الكائنية من أول class لحد SOLID، كلهم باللغة اللي بتختارها: الشرح والكود والتمارين."
ICON = "box"
EXTRA_JS = ["playground.js", "lesson.js"]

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
    out, kind, items, listed = [], None, [], False

    def flush():
        nonlocal kind, items, listed
        if items:
            if kind == "ul" and len(items) == 1 and not listed:
                out.append(f"<p>{inline(items[0])}</p>")
            elif kind == "ul":
                out.append('<ul class="bul">' + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>")
            else:
                out.append('<ol class="points steps">' + "".join(f"<li><span>{inline(i)}</span></li>" for i in items) + "</ol>")
        kind, items, listed = None, [], False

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
            listed = True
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


GUIDE = {}  # slug -> [step]: each step has a title, explanation, a practice task and hints; its code is `slug#n` in code/<slug>.txt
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
                    _hints = [h.strip() for h in re.split(r"\|(?!(?:(?!\[\[).)*\]\])", _ln[2:])]  # a `|` inside [[...]] belongs to the choice
                else:
                    _text.append(_ln)
            _steps.append(dict(title=_title.strip(), text="\n".join(_text).strip(), task=_task, hints=_hints))
        GUIDE[_slug.strip()] = _steps


ALL = oop_langs.ALL
NAMES = oop_langs.NAMES
FITS = {"php": "لو شغال على مواقع أو Laravel أو WordPress", "python": "أبسط صيغة، ومناسبة لو دي أول لغة ليك", "js": "لو شغال على الويب",
        "ts": "JavaScript ومعاها أنواع", "java": "لو بتدرسها في الكلية أو هتعمل Android", "cs": "لو رايح على ‎.NET أو Unity",
        "cpp": "لو بتدرسها في الكلية أو داخل على الألعاب"}
_words = {}


def words(slug, lang):
    """The text translator of a lesson for one language (see oop_langs.Words)."""
    if (slug, lang) not in _words:
        _words[slug, lang] = oop_langs.Words([c[lang] for k, c in EX["code"].items() if re.split(r"[~#]", k)[0] == slug and lang in c], lang)
    return _words[slug, lang].text


def per_lang(slug, build, tag="div"):
    """`build(t)` renders a part of the lesson, where t(text) writes text in one language. Languages that come out the same share
    one copy; the others are marked with data-for and the page shows the learner's language only (see style.css)."""
    groups = {}
    for lang in ALL:
        groups.setdefault(build(words(slug, lang)), []).append(lang)
    if len(groups) == 1:
        return next(iter(groups))
    return "".join(f'<{tag} class="for" data-for="{" ".join(langs)}">{html}</{tag}>' for html, langs in groups.items() if html)


def quiz_text(slug):
    return lambda text: per_lang(slug, lambda t: inline(t(text)), "span")


def picker():
    cards = "".join(f'<li><button type="button" data-pick="{l}">{lang_icon(l)}<b dir="ltr">{NAMES[l]}</b><span>{FITS[l]}</span></button></li>' for l in ("python", "js", "java", "php", "cs", "ts", "cpp"))
    return (f'<section class="choose" aria-labelledby="choose-h"><h2 id="choose-h">هتتعلم الـ OOP بأنهي لغة؟</h2>'
            f'<p>الدروس كلها هتظهر باللغة دي بس: الشرح والكود والتمارين. تقدر تغيّرها في أي وقت، وتقدّمك هيفضل محفوظ.</p><ul>{cards}</ul></section>')


def my_lang():
    names = "".join(f'<span class="for" data-for="{l}">{lang_icon(l)}<b dir="ltr">{NAMES[l]}</b></span>' for l in ALL)
    return f'<p class="mylang">بتتعلم بـ {names}<button type="button" class="change-lang">غيّر اللغة</button></p>'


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
    out = [dict(u=f"{ID}/{s}.html", t=p["en"], s=p["ar"], c=TITLE, k=oop_langs.CHOICE.sub("", " ".join([p["intent"], p["problem"], p["use"], p["walk"]]))) for s, p in lessons.items()]
    out += [dict(u=f"{ID}/{s}.html", t=p["title"], s=p["lead"], c=TITLE, k=p["body"]) for s, p in pages.items()]
    out += [dict(u=f"{ID}/{s}.html", t=f[0], s=f[1], c=TITLE, k=f[2]) for s, f in FAMILIES.items()]
    return out


def cards(fam):
    return '<ol class="wall">' + "".join(
        f'<li><a href="{s}.html">{emb(s)}<b dir="ltr">{e(p["en"])}</b><span>{p["ar"]}</span><p>{inline(p["intent"])}</p></a></li>'
        for s, p in lessons.items() if p["family"] == fam) + "</ol>"


def trace_block(key):
    """The line-by-line player: the learner's code, with the objects, variables and output after every line that ran.
    A language where some step has no sure counterpart gets no player."""
    source, packs, code = TRACES.get(key), "", EX["code"][key]
    have = []
    for lang in ALL if source else ():
        data = oop_langs.plain(source) if lang == "python" else oop_langs.translate(source, code["python"], code[lang], lang)
        if data:
            have.append(lang)
            packs += f'<script type="application/json" class="tdata" data-lang="{lang}">{js_data(dict(data, code=code[lang].rstrip()))}</script>'
    if not have:
        return ""
    return (f'<details class="trace for-block" data-for="{" ".join(have)}"><summary>شوف الـ objects وهي بتتغيّر، سطر سطر</summary>'
            f'<div class="tr-bar"><button type="button" class="tr-next">السطر الجاي</button><button type="button" class="tr-prev">ارجع سطر</button>'
            f'<button type="button" class="tr-play">شغّل لوحده</button><input type="range" min="0" value="0" aria-label="مكانك في التنفيذ"><span class="tr-count" dir="ltr"></span></div>'
            f'<ul class="tr-say" aria-live="polite"></ul>'
            f'<div class="tr-main" dir="ltr"><ol class="tr-code" tabindex="0" aria-label="الكود"></ol><div class="tr-mem"></div></div>'
            f'<p class="outlabel">اتطبع لحد دلوقتي</p><pre class="tr-out" dir="ltr"><code></code></pre>{packs}</details>')


def code_block(slug, key=None, extra=True):
    """The example in every language (the page shows the learner's), with the real output covered until they have guessed it.
    A guide step passes its own key and gets no "try it" box (its practice follows)."""
    key = key or slug
    out = "".join(
        f'<div class="code guess for-block" data-lang="{lang}" data-for="{lang}"><div class="tabs"><span class="lang-name">{lang_icon(lang)}<b dir="ltr">{label}</b></span><button class="copy">Copy الكود</button></div>'
        f'<pre dir="ltr" tabindex="0"><code>{highlight(EX["code"][key][lang], lang)}</code></pre>'
        f'<p class="outlabel">الـ Output</p><pre class="out" dir="ltr"><code>{e(EX["out"][key][lang])}</code></pre>'
        f'<div class="guess-ask"><p>قبل ما تكشف: الكود ده هيطبع إيه؟</p><button type="button" class="guess-btn">اكشف الـ output</button></div></div>'
        for lang, label in LANGS if lang in EX["code"][key])
    out = f'<div class="codeset">{out}</div>'
    if key == slug:
        out += '<details class="try"><summary>عدّل الكود وشغّله</summary><div class="cbox" data-mode="example"></div></details>'
    return out + (trace_block(key) if extra else "")


def js_data(obj):
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


def hint_sets(slug, hints):
    return {l: [h for h in map(words(slug, l), hints) if h] for l in ALL}


def step_practice(slug, key, task, hints):
    data = dict(id=f"{ID}/{key}", expected=EX["out"][key]["python"], starter=EX["code"][key + "~st"], solution=EX["code"][key], hints=hint_sets(slug, hints))
    return (f'<details class="turn"><summary>دورك: كمّل الجزء الناقص من غير ما تبص فوق</summary><div class="challenge step-ex">{per_lang(slug, lambda t: prose(t(task)))}'
            f'<div class="cbox" data-mode="challenge"><script type="application/json" class="cdata">{js_data(data)}</script></div></div></details>')


def challenge_block(slug, p):
    st, ch = EX["code"].get(f"{slug}~st"), EX["code"].get(f"{slug}~ch")
    if not (st and ch):
        return ""
    data = dict(id=f"{ID}/{slug}", expected=EX["out"][f"{slug}~ch"]["python"], starter=st, solution=ch,
                hints=hint_sets(slug, p.get("hint", "").split("\n")))
    return (f'<div class="challenge"><h2>التحدي: كمّل الكود بإيدك</h2>{per_lang(slug, lambda t: prose(t(p["challenge"])))}'
            f'<p class="expect-label">الـ output المطلوب</p><pre class="out" dir="ltr"><code>{e(data["expected"])}</code></pre>'
            f'<div class="cbox" data-mode="challenge"><script type="application/json" class="cdata">{js_data(data)}</script></div></div>')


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
        demo = """<div class="vsdemo" data-step="0"><div class="vsd-bar"><button type="button" class="vsd-next">الخطوة الجاية</button><button type="button" class="vsd-reset">من الأول</button><span class="vsd-step" aria-live="polite"></span></div><div class="vs">
<div class="vsd-col vs-a"><h4>OOP: <code>cart</code></h4><div class="vsd-box"><b>Cart</b><div class="vsd-row">items = <i class="chip">100</i><i class="chip new" data-from="1">50</i></div>
<div class="vsd-out" data-from="2"><code>cart.total()</code> ← <b>150</b></div></div>
<p class="vsd-say" data-at="0">عندنا object واحد بيشيل قايمة الأسعار.</p><p class="vsd-say" data-at="1"><b>نفس الـ object</b> اتعدّل: الحالة اتغيّرت من جوه.</p><p class="vsd-say" data-at="2">بيحسب من الحالة اللي جواه، فالنتيجة بتعتمد على اللي حصل قبل كده.</p></div>
<div class="vsd-col vs-b"><h4>Functional: <code>prices</code></h4><div class="vsd-box"><div class="vsd-row" data-until="0">prices = <i class="chip">100</i></div><div class="vsd-row old" data-from="1">prices = <i class="chip">100</i> <small>زي ما هي</small></div>
<div class="vsd-row" data-from="1">prices2 = <i class="chip">100</i><i class="chip new">50</i> <small>قايمة جديدة</small></div>
<div class="vsd-out" data-from="2"><code>total(prices2)</code> ← <b>150</b></div></div>
<p class="vsd-say" data-at="0">عندنا بيانات عادية ودالة بتاخدها.</p><p class="vsd-say" data-at="1">مفيش حاجة اتعدّلت: عملنا <b>نسخة جديدة</b> والأصلية فضلت.</p><p class="vsd-say" data-at="2">نفس المدخل يدّي نفس المخرج في أي وقت.</p></div></div></div>"""
    return (f'<h2>الفرق بالرسمة</h2><div class="vs vs-table"><div class="vs-corner"></div>'
            f'<div class="vs-h vs-a">{icon(ia, size=30)}<b>{e(a)}</b></div><div class="vs-h vs-b">{icon(ib, size=30)}<b>{e(b)}</b></div>{cells}</div>'
            f'{"<h3>جرّبها خطوة خطوة</h3>" if demo else ""}{demo}')


def lesson_page(p):
    """A lesson is a row of screens, one idea on each: the problem, the idea, the small steps, the whole code, the challenge, the summary."""
    sl, fam = p["slug"], p["family"]
    key = f"{ID}/{sl}"
    def L(build, tag="div"):
        return per_lang(sl, build, tag)

    def text(raw):
        return L(lambda t: prose(t(raw)))

    def ticks(lines, cls):
        return L(lambda t: f'<ul class="ticks {cls}">' + "".join(f"<li>{inline(x)}</li>" for x in map(t, lines.split("\n")) if x) + "</ul>")

    def numbered(lines):
        return L(lambda t: '<ol class="points steps">' + "".join(f"<li><span>{inline(x)}</span></li>" for x in map(t, lines.split("\n")) if x) + "</ol>")

    parts = L(lambda t: '<ul class="terms">' + "".join(f'<li><b dir="ltr">{inline(t(a))}</b><span>{inline(t(b))}</span></li>' for a, b in (x.split(" :: ") for x in p["parts"].split("\n"))) + "</ul>")
    related = "".join(f'<li><a href="{s}.html">{emb(s)}<b dir="ltr">{e(lessons[s]["en"])}</b></a><span>{L(lambda t: inline(t(note)), "span")}</span></li>'
                      for s, note in (x.split(" :: ") for x in p["related"].split("\n")) if s in lessons)  # check_oop.py fails on unknown slugs

    steps = GUIDE.get(sl, [])
    pain = f"{sl}#0"  # optional: the program without OOP, with its bug, before the problem is explained
    problem = (f'{text(p["problem"])}{code_block(sl, pain, extra=False)}<div class="after-guess">{text(p["after"])}{scene(key + ".p")}</div>' if pain in EX["code"] and p.get("after")
               else f'{scene(key + ".p")}{text(p["problem"])}')
    screens = [("problem", "المشكلة", f'<h2>المشكلة</h2>{problem}'),
               ("idea", "الفكرة", f'<h2>الفكرة</h2>{scene(key + ".s")}{text(p["solution"])}'
                                  f'<aside class="like"><h3>زي إيه في الحقيقة؟</h3>{scene(key + ".a")}{text(p["analogy"])}</aside>')]
    if p.get("compare"):
        screens.append(("compare", "الفرق", compare_block(p)))
    screens += [(f"step-{n}", f"خطوة {n}",
                 f'<p class="kicker">خطوة {n} من {len(steps)}</p><h2>{L(lambda t: inline(t(st["title"])), "span")}</h2>{text(st["text"])}'
                 f'{code_block(sl, f"{sl}#{n}")}{step_practice(sl, f"{sl}#{n}", st["task"], st["hints"])}') for n, st in enumerate(steps, 1)]
    screens += [("code", "الكود كامل",
                 f'<h2>كل الخطوات في كود واحد</h2>{code_block(sl)}<h3>الكود شغال إزاي</h3>{numbered(p["walk"])}'
                 f'<details class="more"><summary>الـ class diagram ومين بيعمل إيه</summary>'
                 f'<div class="figure" tabindex="0" dir="ltr">{diagram(p["diagram"], p["en"])}</div>{parts}</details>'),
                ("challenge", "التحدي", challenge_block(sl, p)),
                ("summary", "الخلاصة",
                 f'<h2>الخلاصة</h2><p class="gist">{L(lambda t: inline(t(p["intent"])), "span")}</p>'
                 f'<div class="pair"><div class="yes"><h3>استخدمها لما</h3>{ticks(p["use"], "yep")}</div><div class="no"><h3>ابعد عنها لما</h3>{ticks(p["avoid"], "nope")}</div></div>'
                 f'<details class="more"><summary>هتكسب إيه، وخد بالك من إيه، وتطبقها إزاي</summary>'
                 f'<div class="pair"><div><h3>هتكسب إيه</h3>{ticks(p["pros"], "yep")}</div><div><h3>خد بالك من إيه</h3>{ticks(p["cons"], "nope")}</div></div>'
                 f'<h3>تطبقها إزاي</h3>{numbered(p["steps"])}</details>'
                 f'<!--quiz--><section id="related"><h2>دروس قريبة</h2><ul class="related">{related}</ul></section>')]
    tabs = "".join(f'<li><a href="#{i}"><i>{n}</i>{name}</a></li>' for n, (i, name, _) in enumerate(screens, 1))
    body = "".join(f'<section class="screen" id="{i}" data-name="{name}">{html}</section>' for i, name, html in screens)
    return f"""{picker()}<div class="needs-lang">{my_lang()}<article class="{fam} screens">
<header class="hero">{emblem(p['emblem'], fam, 132)}<div>
<h1 dir="ltr">{e(p['en'])}</h1><p class="ar">{p['ar']}</p>
<p class="lead">{inline(p['intent'])}</p>
<p class="meta"><a href="{fam}.html">{FAMILIES[fam][0]}</a>{level(p['level'])}</p>
</div></header>
<nav class="stations" aria-label="خطوات الدرس"><ol>{tabs}</ol></nav>
{body}
<div class="walkbar" hidden><button type="button" class="w-prev">اللي قبلها</button><span class="w-count" aria-live="polite"></span><button type="button" class="w-next">التالي: <b></b></button></div>
<p class="w-allp"><button type="button" class="w-all" hidden>اعرض الدرس كله في صفحة</button></p>
</article></div>"""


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
            f'<section class="band {fam}"><h2><a href="{fam}.html">{ar}</a> <span dir="ltr">{en}</span></h2><p>{inline(lead)}</p>{cards(fam)}</section>'
            for fam, (ar, en, lead, _) in FAMILIES.items())
        return (f'<header class="course-head"><h1>OOP بالمصري: فكّر بالـ objects</h1><p class="lead">{BLURB}</p></header>{picker()}<div class="needs-lang">{my_lang()}'
                f'<p class="actions"><a class="button" href="what-is.html">ابدأ من الصفر</a><a class="button ghost" href="playground.html">افتح الـ Playground</a></p>{fams}</div>'), "course", False
    if slug in FAMILIES:
        ar, en, lead, when = FAMILIES[slug]
        return f'{picker()}<div class="needs-lang">{my_lang()}<article class="{slug}"><h1>{ar}</h1><p class="lead">{inline(lead)}</p><p>{inline(when)}</p>{cards(slug)}</article></div>', "family", False
    if slug == "playground":
        return playground_page(), "playground", False
    if slug == "glossary":
        return glossary_page(), "", False
    if slug in pages:
        p = pages[slug]
        vis = scene(f"{ID}/{slug}.v") if p["scene"] else ""
        return f'<article class="prose"><h1>{p["title"]}</h1><p class="lead">{p["lead"]}</p>{vis}{prose(p["body"])}</article>', "", False
    return lesson_page(lessons[slug]), "lesson", True
