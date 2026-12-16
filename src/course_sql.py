"""SQL course: 33 lessons from SELECT to EXPLAIN, with real results from MariaDB."""
import json, pathlib, re
from common import e, inline, paragraphs, points, markdown, level, parse_pages
from highlight import highlight_sql as highlight
from visuals import icon, pick, scene, SCENES
from sql.content import lessons

SRC = pathlib.Path(__file__).parent / "sql"
ID = "sql"
RES = json.loads((SRC / "results.json").read_text())
TITLE = "SQL"
TITLE_AR = "SQL من الصفر"
TITLE_SIDE = "SQL From Zero"
BLURB = "33 درس من أول SELECT لحد EXPLAIN: رسومات، وشكل الـ data قبل وبعد، وكود بنتيجته الحقيقية، وتمرين بحله."
ICON = "papyrus"

FAMILIES = {
    "beginner": ("المستوى المبتدئ", "Beginner", "تقرا الـ data وتفلترها وتلخصها وتعدلها.",
                 "ابدأ من هنا لو عمرك ما كتبت query، أو بتكتبها بالتجربة ومش فاهم ليه بتشتغل."),
    "intermediate": ("المستوى المتوسط", "Intermediate", "تربط الـ tables ببعض، وتكتب queries مركبة، وتصمم صح.",
                     "ابدأ هنا لو `SELECT` و `GROUP BY` سهلين عليك، بس الـ joins لسه بتلخبطك."),
    "advanced": ("المستوى المتقدم", "Advanced", "تحليل، وأداء، وتزامن، وأمان.",
                 "هنا الفرق بين query بتشتغل و query تنفع في الـ production."),
}
LEARN = ["what-is", "setup", "query-order", "roadmap"]
TOOLS = ["cheatsheet", "glossary", "playground"]
ICON_FOR = dict(zip(
    "select where conditions null order-limit functions aggregate group-by having create-table insert-update-delete constraints "
    "inner-join outer-join self-cross-join subquery exists set-operations case cte views normalization "
    "window-rank window-running recursive-cte indexes explain transactions locks-isolation procedures triggers json security".split(),
    "list filter puzzle question sort gear calc layers filter form wrench shield "
    "link hub copy box eye folder scale flag screen file "
    "crown chart tree index bolt coin lock code bell palette key".split()))

LESSONS_D = lessons()
LESSONS = list(LESSONS_D)
ORDER_L = LESSONS
pages = parse_pages(SRC / "content" / "pages.txt")
for _slug, _p in pages.items():
    SCENES[f"{ID}/{_slug}.v"] = _p["scene"]
for _slug, _p in LESSONS_D.items():
    for _kind in "psa":
        SCENES[f"{ID}/{_slug}.{_kind}"] = _p[_kind]

# ---------- real results ----------
def cell(v):
    return '<i class="nul">NULL</i>' if v is None else f"<bdi>{e(v)}</bdi>"


def grid(t, limit=12, col_class=None, row_class=None, cell_class=None):
    head = "".join(f"<th>{e(c)}</th>" for c in t["cols"])
    body = []
    for i, row in enumerate(t["rows"][:limit]):
        tds = []
        for c, v in zip(t["cols"], row):
            classes = " ".join(filter(None, [col_class and col_class(c), cell_class and cell_class(c, v)]))
            tds.append(f'<td class="{classes}">{cell(v)}</td>' if classes else f"<td>{cell(v)}</td>")
        body.append(f'<tr class="{row_class(i, row) if row_class else ""}">{"".join(tds)}</tr>')
    more = len(t["rows"]) - limit
    note = f'<p class="more">و كمان {more} rows</p>' if more > 0 else ""
    if not t["rows"]:
        note = '<p class="more">Empty set: مفيش ولا row</p>'
    return f'<div class="scroll" tabindex="0" dir="ltr"><table class="grid"><thead><tr>{head}</tr></thead><tbody>{"".join(body)}</tbody></table></div>{note}'


def code_block(codes, who=""):
    badge = {"B": '<span class="who">Session B: اتصال تاني</span>', "report": '<span class="who">داخل بـ report_user</span>'}.get(who, "")
    code = "\n\n".join(codes)
    return (f'<div class="code"><div class="tabs"><span>SQL</span>{badge}<button class="copy">Copy الكود</button></div>'
            f'<pre dir="ltr" tabindex="0"><code>{highlight(code)}</code></pre></div>')


def script(results):
    out, pending, who = [], [], ""

    def flush(tail):
        out.append(f'<div class="stmt">{code_block(pending, who)}{tail}</div>')
        pending.clear()

    done = '<p class="ok">✓ اتنفذ من غير errors</p>'
    for r in results:
        if pending and (r["who"] != who or "error" in r):
            flush(done)
        who = r["who"]
        pending.append(r["code"])
        if "table" in r:
            flush(grid(r["table"]))
        elif "error" in r:
            flush(f'<p class="err" dir="ltr"><bdi>{e(r["error"])}</bdi></p>')
    if pending:
        flush(done)
    return "".join(out)


def picture(p):
    pic = RES[p["slug"]]["pic"]
    inputs = pic["inputs"]
    group = pic.get("group")
    key = [k.strip() for k in pic["key"].split("=")] if "key" in pic else None
    values = []

    def colour(v):
        if v is None:
            return ""
        if v not in values:
            values.append(v)
        return f"g{values.index(v) % 6}"

    tables = []
    for n, t in enumerate(inputs):
        cols = pic.get("cols", []) if n == 0 else []
        hit = t.get("hit")
        row_class = None
        if hit is not None:
            row_class = lambda i, row, hit=hit: "hit" if i in hit else "miss"
        elif group and group in t["cols"]:
            row_class = lambda i, row, at=t["cols"].index(group): colour(row[at])
        cell_class = None
        if key:
            col = key[min(n, 1)]
            cell_class = lambda c, v, col=col: colour(v) if c == col else ""
        col_class = lambda c, cols=cols: "col" if c in cols else ""
        tables.append(f'<div class="tb"><b dir="ltr">{e(t["name"])}</b>{grid(t, 8, col_class, row_class, cell_class)}</div>')

    why = ""
    if "where" in pic:
        why = f'<p class="why">الأصفر هو اللي ينطبق عليه <code dir="ltr">{e(pic.get("show", pic["where"]))}</code></p>'
    elif group:
        why = f'<p class="why">كل لون = مجموعة حسب <code dir="ltr">{e(group)}</code></p>'
    elif key:
        why = '<p class="why">نفس اللون = نفس قيمة الـ key</p>'
    elif pic.get("cols"):
        why = '<p class="why">الـ columns المتلونة هي اللي بنشتغل عليها</p>'

    result = ""
    if "out" in pic:
        o = pic["out"]
        row_class = cell_class = None
        if group and group in o["cols"]:
            row_class = lambda i, row, at=o["cols"].index(group): colour(row[at])
        if key:
            cell_class = lambda c, v: colour(v) if c in key and v in values else ""
        result = (f'<div class="result"><p class="arrow"><span>{inline(pic.get("label", "النتيجة"))}</span></p>'
                  f'<div class="tb">{grid(o, 8, row_class=row_class, cell_class=cell_class)}</div></div>')
    button = '<button class="run">شغّلها خطوة خطوة</button>' if why or result else ""
    return (f'<figure class="pic"><figcaption><b>على الـ data الحقيقية</b>{button}</figcaption>'
            f'<div class="flow"><div class="inputs">{"".join(tables)}</div>{why}{result}</div></figure>')


def badge(slug, size=34):
    return f'<span class="badge">{icon(ICON_FOR.get(slug, "book"), size=size)}</span>'


def cards(fam):
    return '<ol class="wall">' + "".join(
        f'<li><a href="{s}.html">{badge(s)}<b dir="ltr">{e(p["en"])}</b><span>{p["ar"]}</span><p>{inline(p["intent"])}</p></a></li>'
        for s, p in LESSONS_D.items() if p["family"] == fam) + "</ol>"


PG_FILE = SRC / "playground_ok.json"
PG = json.loads(PG_FILE.read_text()) if PG_FILE.exists() else {}
SCHEMA = [("customers", "id, name, city, email, joined_on"), ("employees", "id, name, dept, salary, manager_id, hired_on"),
          ("categories", "id, name, parent_id"), ("products", "id, name, category_id, price, stock"),
          ("orders", "id, customer_id, employee_id, ordered_on, status"), ("order_items", "order_id, product_id, qty, unit_price"),
          ("accounts", "id, owner, balance"), ("product_specs", "product_id, specs (JSON)")]
NOTE = "بيشتغل في المتصفح بمحرك SQLite وعلى نفس الـ data. شكل الأرقام العشرية وبعض الدوال ممكن يختلف شوية عن MariaDB."


def sqlbox(sql, title="جرّب الأمر بنفسك", rows=7, fresh=False):
    extra = '<button class="fresh" type="button">رجّع الـ data</button>' if fresh else ""
    return (f'<div class="sqlbox"><div class="bar"><b>{title}</b><button class="go" type="button">Run</button>'
            f'<button class="reset" type="button">رجّع الكود</button>{extra}</div>'
            f'<textarea dir="ltr" spellcheck="false" rows="{rows}" aria-label="SQL editor">{e(sql)}</textarea>'
            f'<div class="sqlout" aria-live="polite"></div><p class="sqlnote">{NOTE}</p></div>')


def playground_page():
    schema = "".join(f'<h3 dir="ltr">{t}</h3><code dir="ltr">{c}</code>' for t, c in SCHEMA)
    examples = "".join(f'<button class="ex" type="button" data-sql="{e(v["sql"])}">{e(LESSONS_D[k]["en"])}</button>' for k, v in PG.items())
    return (f'<article class="prose beginner"><h1>SQL Playground</h1><p class="lead">اكتب أي أمر SQL وشوف النتيجة في المتصفح، على نفس الـ data اللي في الدروس. مفيش حاجة بتتبعت لأي سيرفر.</p>'
            f'<div class="pg"><div>{sqlbox("SELECT name, city FROM customers ORDER BY name;", "اكتب هنا", 10, True)}'
            f'<p class="skip-note">اضغط Ctrl+Enter عشان تشغّل. تقدر تكتب أكتر من أمر ورا بعض، وبتتعرض نتيجة كل أمر بيرجّع rows. الـ data بترجع زي أول مرة لما تقفل الصفحة أو تضغط "رجّع الـ data".</p></div>'
            f'<aside><h2 style="margin-top:0;font-size:1.1rem">الجداول</h2>{schema}<h3>أمثلة من الدروس</h3>{examples}</aside></div></article>')


def lesson_page(p):
    slug = p["slug"]
    parts = "".join(f'<li><span class="pi">{icon(pick(a + " " + b, "parts"), size=34)}</span><span><b><bdi>{e(a)}</bdi></b>{inline(b)}</span></li>'
                    for a, b in (x.split(" :: ") for x in p["parts"].split("\n")))
    related = "".join(
        f'<li><a href="{s}.html">{badge(s, 28)}<b><bdi>{e(title_of(s))}</bdi></b></a><span>{inline(note)}</span></li>'
        for s, note in (x.split(" :: ") for x in p["related"].split("\n")))
    toc = [("problem", "المشكلة"), ("solution", "الحل"), ("how", "بيشتغل إزاي"), ("code", "الكود"), ("when", "إمتى وإزاي"), ("try", "جرّب بنفسك"), ("related", "دروس قريبة")]
    main = f"""<article class="{p['family']}">
<header class="hero">{badge(slug, 84)}<div>
<h1 dir="ltr">{e(p['en'])}</h1><p class="ar">{p['ar']}</p>
<p class="lead">{inline(p['intent'])}</p>
<p class="meta"><a href="{p['family']}.html">{FAMILIES[p['family']][0]}</a><span>الدرس {ORDER_L.index(slug) + 1} من {len(ORDER_L)}</span>{level(p['level'])}</p>
</div></header>
<nav class="toc" aria-label="أقسام الصفحة">{''.join(f'<a href="#{a}">{b}</a>' for a, b in toc)}</nav>
<section id="problem"><h2>المشكلة</h2>{scene(f"{ID}/{slug}.p")}{paragraphs(p["problem"])}</section>
<section id="solution"><h2>الحل</h2>{scene(f"{ID}/{slug}.s")}{paragraphs(p["solution"])}
<aside>{scene(f"{ID}/{slug}.a")}{paragraphs(p["analogy"])}</aside></section>
<section id="how"><h2>بيشتغل إزاي</h2>{picture(p)}
<h3>كل جزء بيعمل إيه</h3><ul class="points parts">{parts}</ul>
<h3>بيتنفذ بالترتيب ده</h3>{points(p["steps"], "steps", "ol")}</section>
<section id="code"><h2>الكود والنتيجة</h2>{script(RES[slug]["sql"])}{sqlbox(PG[slug]["sql"], fresh=False) if slug in PG else ""}<h3>إيه اللي حصل</h3>{points(p["walk"], "walk", "ol")}</section>
<section id="when"><h2>تستخدمه إمتى</h2>{points(p["use"], "use")}
<div class="trade"><div><h3>أخطاء مشهورة</h3>{points(p["mistakes"], "cons")}</div><div><h3>نصايح</h3>{points(p["tips"], "pros")}</div></div></section>
<section id="try"><h2>جرّب بنفسك</h2><p class="task">{inline(p["exercise"])}</p>
<details><summary>وريني الحل</summary>{script(RES[slug]["answer"])}</details></section>
<section id="related"><h2>دروس قريبة</h2><ul class="related">{related}</ul></section>
</article>"""
    return main



# ---------- course structure ----------
ORDER = ["index", *LEARN] + [x for f in FAMILIES for x in [f, *[s for s, p in LESSONS_D.items() if p["family"] == f]]] + TOOLS


def title_of(slug):
    if slug in LESSONS_D:
        return LESSONS_D[slug]["en"]
    if slug in FAMILIES:
        return FAMILIES[slug][0]
    if slug == "playground":
        return "SQL Playground"
    return TITLE_AR if slug == "index" else pages[slug]["title"]


def nav_groups():
    out = [("قبل ما تبدأ", "", [("index", "نظرة على الكورس", "")] + [(s, inline(pages[s]["title"]), "") for s in LEARN])]
    for fam, (ar, *_) in FAMILIES.items():
        items = [(fam, "نظرة سريعة", "")] + [(s, f'<span dir="ltr">{e(p["en"])}</span>', p["ar"]) for s, p in LESSONS_D.items() if p["family"] == fam]
        out.append((ar, fam, items))
    out.append(("مراجع سريعة", "", [(s, e(pages[s]["title"]) if s in pages else "SQL Playground", "") for s in TOOLS]))
    return out


def description(slug):
    return LESSONS_D[slug]["intent"].replace("`", "") if slug in LESSONS_D else "شرح SQL بالمصري من الصفر للمتقدم بأمثلة ونتايج حقيقية."


def search_entries():
    index = [dict(u=f"{ID}/{s}.html", t=p["en"], s=p["ar"], c=TITLE, k=" ".join([p[x] for x in ("intent", "problem", "solution", "use", "mistakes", "sql")]))
             for s, p in LESSONS_D.items()]
    index += [dict(u=f"{ID}/{s}.html", t=p["title"], s=p["lead"], c=TITLE, k=p["body"]) for s, p in pages.items()]
    index += [dict(u=f"{ID}/{s}.html", t=f[0], s=f[1], c=TITLE, k=f[2]) for s, f in FAMILIES.items()]
    index.append(dict(u=f"{ID}/playground.html", t="SQL Playground", s="جرّب SQL في المتصفح", c=TITLE, k="playground تجربة اكتب query شغّل editor"))
    return index


def render(slug):
    if slug == "index":
        fams = "".join(
            f'<section class="band {fam}"><h2><a href="{fam}.html">{ar}</a><span dir="ltr">{en}</span></h2><p>{inline(lead)}</p>{cards(fam)}</section>'
            for fam, (ar, en, lead, _) in FAMILIES.items())
        return (f'<header class="course-head"><h1>SQL بالمصري، من أول <bdi>SELECT</bdi> لحد <bdi>EXPLAIN</bdi></h1><p class="lead">{BLURB}</p>'
                f'<p class="actions"><a class="button" href="select.html">ابدأ أول درس</a><a class="button ghost" href="setup.html">جهّز الـ database</a>'
                f'<a class="button ghost" href="playground.html">Playground</a></p></header>{fams}'), "course", False
    if slug in FAMILIES:
        ar, en, lead, when = FAMILIES[slug]
        return f'<article class="{slug}"><h1>{ar}</h1><p class="lead">{inline(lead)}</p><p>{inline(when)}</p>{cards(slug)}</article>', "family", False
    if slug == "playground":
        return playground_page(), "playground", False
    if slug in pages:
        p = pages[slug]
        return f'<article class="prose beginner"><h1>{p["title"]}</h1><p class="lead">{p["lead"]}</p>{scene(f"{ID}/{slug}.v")}{markdown(p["body"])}</article>', "", False
    return lesson_page(LESSONS_D[slug]), "lesson", True
