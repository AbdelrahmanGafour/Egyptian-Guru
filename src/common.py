"""Helpers shared by all three courses: text markup, point lists, quiz blocks."""
import html, random, re
from visuals import icon, pick, strip, POINT_ART

e = html.escape


def inline(s):
    spans = []

    def keep(m):
        spans.append(f'<code dir="ltr">{e(m[1], quote=False)}</code>')
        return f"\0{len(spans) - 1}\0"

    s = e(re.sub(r"`(.+?)`", keep, s), quote=False)
    s = re.sub(r"\[(.+?)\]\((.+?)\)", r'<a href="\2">\1</a>', s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)([^*\n]+?)(?<!\s)\*(?![\w*])", r"<em dir='ltr'>\1</em>", s)
    return re.sub("\0(\\d+)\0", lambda m: spans[int(m[1])], s)


def paragraphs(text):
    return "".join(f"<p>{inline(p)}</p>" for p in text.strip().split("\n\n"))


def art(key, n, fallback):
    """The hand-made strip for point n of a list when it exists, else the single keyword icon."""
    k = f"{key}.{n}" if key else ""
    return strip(k)[0] if k in POINT_ART else f'<span class="pi">{icon(fallback, size=34)}</span>'


def points(lines, kind, tag="ul", key=None):
    used, items = [], ""
    for n, x in enumerate(filter(None, lines.strip().split("\n")), 1):
        used.append(pick(x, kind, used[-7:]))
        items += f'<li>{art(key, n, used[-1])}<span>{inline(x)}</span></li>'
    return f'<{tag} class="points {kind}">{items}</{tag}>'


def markdown(text):
    out = []
    for block in re.split(r"\n\s*\n|\n(?=## )|(?<=\n)(?=\| )(?<!\|\n)", text.strip()):
        block = block.strip()
        if not block:
            continue
        if block.startswith("## "):
            head, _, rest = block.partition("\n")
            out.append(f"<h2>{inline(head[3:])}</h2>")
            if rest:
                out.append(markdown(rest))
        elif block.startswith("|"):
            head, *body = [[c.strip() for c in r.strip("| ").split(" | ")] for r in block.split("\n")]
            out.append('<div class="scroll" tabindex="0"><table><thead><tr>' + "".join(f"<th>{inline(c)}</th>" for c in head)
                       + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body)
                       + "</tbody></table></div>")
        elif block.startswith("- "):
            out.append(points(re.sub(r"(?m)^- ", "", block), "text"))
        else:
            out.append(f"<p>{inline(block)}</p>")
    return "".join(out)


def level(n):
    return (f'<span class="level" role="img" aria-label="الصعوبة {n} من 3">'
            + "".join(f'<i class="{"on" if k < n else ""}"></i>' for k in range(3)) + "</span>")


def parse_pages(path):
    """`@ slug | title | lead` blocks (an optional `scene:` line follows for SQL)."""
    pages = {}
    for block in re.split(r"(?m)^@ ", path.read_text())[1:]:
        head, _, body = block.partition("\n")
        slug, title, lead = [x.strip() for x in head.split("|")]
        scene_line = None
        if body.startswith("scene: "):
            scene_line, _, body = body.partition("\n")
            scene_line = scene_line.removeprefix("scene: ")
        pages[slug] = dict(title=title, lead=lead, body=body, scene=scene_line)
    return pages


# ---------- quizzes ----------
# format:  @ slug  /  ? question  /  + right answer  /  - wrong answer (2 or 3)  /  ! why
def parse_quiz(path):
    quiz = {}
    if not path.exists():
        return quiz
    for block in re.split(r"(?m)^@ ", path.read_text())[1:]:
        slug, _, rest = block.partition("\n")
        items = []
        for q in re.split(r"(?m)^\? ", rest)[1:]:
            lines = [l for l in q.strip().split("\n") if l.strip()]
            item = dict(q=lines[0], right=None, wrong=[], why="")
            for l in lines[1:]:
                tag, text = l[0], l[1:].strip()
                if tag == "+":
                    item["right"] = text
                elif tag == "-":
                    item["wrong"].append(text)
                elif tag == "!":
                    item["why"] = text
            assert item["right"] and len(item["wrong"]) >= 2 and item["why"], (slug, lines[0])
            items.append(item)
        quiz[slug.strip()] = items
    return quiz


def quiz_block(course, slug, items, fmt=inline):
    if not items:
        return ""
    rnd = random.Random(f"{course}/{slug}")
    out = []
    for n, it in enumerate(items):
        opts = [(it["right"], True)] + [(w, False) for w in it["wrong"]]
        rnd.shuffle(opts)
        # never leave the right answer in the same slot for every question
        buttons = "".join(f'<button type="button" class="opt" data-ok="{int(ok)}">{fmt(t)}</button>' for t, ok in opts)
        out.append(f'<li class="qn"><p class="q">{fmt(it["q"])}</p><div class="opts">{buttons}</div>'
                   f'<p class="why" hidden>{fmt(it["why"])}</p></li>')
    return (f'<section id="quiz" class="quiz" data-id="{course}/{slug}"><h2>اختبر نفسك</h2>'
            f'<p class="hint2">{len(items)} أسئلة سريعة. اختار إجابة وهتعرف الصح فورًا.</p><ol>{"".join(out)}</ol>'
            f'<p class="score" role="status" aria-live="polite" hidden></p>'
            f'<p><button type="button" class="retry" hidden>اعمل الاختبار تاني</button></p></section>')


def done_block(course, slug):
    return (f'<p class="donebar"><button type="button" class="done" data-id="{course}/{slug}" aria-pressed="false">'
            f'<span class="off">علّم الدرس إنه خلص</span><span class="on">الدرس خلص ✓</span></button></p>')
