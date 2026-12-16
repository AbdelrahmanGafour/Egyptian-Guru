"""Icons, explainer scenes and point cards."""
import html, math, pathlib, re

SRC = pathlib.Path(__file__).parent
e = html.escape


def P(d, c="f"):
    return f'<path class="{c}" d="{d}"/>'


def R(x, y, w, h, r=3, c="f"):
    return f'<rect class="{c}" x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/>'


def C(x, y, r, c="f"):
    return f'<circle class="{c}" cx="{x}" cy="{y}" r="{r}"/>'


def L(d):
    return P(d, "l")


# every icon is drawn on a 48x48 grid: f = tinted, w = white, l = line, d = solid accent
ICONS = {
    "code": R(5, 9, 38, 30, 4, "w") + L("M5 17H43") + L("M18 23l-6 5 6 5M30 23l6 5-6 5M26 22l-4 12"),
    "user": C(24, 15, 8) + P("M8 42c0-10 7-16 16-16s16 6 16 16z"),
    "users": C(17, 17, 7) + P("M4 40c0-9 6-14 13-14s13 5 13 14z") + C(33, 14, 6, "w") + P("M30 25c8-2 14 4 14 12H34", "w"),
    "mail": R(5, 11, 38, 27, 4) + L("M7 14l17 13 17-13"),
    "phone": R(13, 4, 22, 40, 5) + R(17, 10, 14, 24, 1, "w") + C(24, 39, 1.6, "d"),
    "chat": P("M6 9h36v24H22l-10 8v-8H6z") + L("M14 18h20M14 25h13"),
    "factory": P("M5 42V22l12 8v-8l12 8v-8h6V8h8v34z") + R(11, 34, 6, 5, 1, "w") + R(23, 34, 6, 5, 1, "w"),
    "box": P("M24 5l18 9v20l-18 9-18-9V14z") + L("M6 14l18 9 18-9M24 23v20"),
    "gear": P("M20 4h8l1 6 5 2 5-4 6 6-4 5 2 5 6 1v8l-6 1-2 5 4 5-6 6-5-4-5 2-1 6h-8l-1-6-5-2-5 4-6-6 4-5-2-5-6-1v-8l6-1 2-5-4-5 6-6 5 4 5-2z") + C(24, 25, 7, "w"),
    "card": R(4, 11, 40, 27, 4) + R(4, 17, 40, 6, 0, "d") + L("M10 31h12"),
    "invoice": P("M11 4h26v40l-5-3-4 3-4-3-4 3-4-3-5 3z", "w") + L("M17 14h14M17 21h14M17 28h8"),
    "file": P("M11 4h18l10 10v30H11z") + P("M29 4v10h10", "w") + L("M17 24h16M17 31h16"),
    "folder": P("M4 10h15l5 6h20v26H4z") + L("M4 21h40"),
    "lock": R(9, 21, 30, 22, 4) + L("M15 21v-6a9 9 0 0118 0v6") + C(24, 31, 3, "d"),
    "key": C(15, 24, 10) + C(15, 24, 3, "w") + L("M25 24h19M37 24v9M44 24v6"),
    "pin": P("M24 44C14 31 10 25 10 18a14 14 0 0128 0c0 7-4 13-14 26z") + C(24, 18, 5, "w"),
    "ticket": P("M4 13h40v8a4 4 0 000 8v8H4v-8a4 4 0 000-8z") + L("M31 15v4M31 23v4M31 31v4M11 21h13M11 29h9"),
    "bell": P("M10 34c4-4 3-9 4-15a10 10 0 0120 0c1 6 0 11 4 15z") + L("M20 40a4 4 0 008 0M24 5v4"),
    "db": P("M9 11v26c0 4 7 6 15 6s15-2 15-6V11z") + '<ellipse class="w" cx="24" cy="11" rx="15" ry="6"/>' + L("M9 24c0 4 7 6 15 6s15-2 15-6"),
    "plug": P("M12 17h24v9a12 12 0 01-24 0z") + L("M18 17V6M30 17V6M24 38v7"),
    "cup": P("M8 17h26v14a11 11 0 01-11 11h-4A11 11 0 018 31z") + L("M34 21h3a6 6 0 010 12h-4M15 4v7M22 4v7M29 4v7"),
    "book": P("M24 11C18 6 10 6 5 9v30c5-3 13-3 19 2 6-5 14-5 19-2V9c-5-3-13-3-19 2z") + L("M24 11v30"),
    "shield": P("M24 4l17 6v13c0 11-8 18-17 21C15 41 7 34 7 23V10z") + L("M16 24l6 6 11-12"),
    "coin": C(24, 24, 19) + C(24, 24, 13, "w") + L("M29 18h-7a3 3 0 000 6h4a3 3 0 010 6h-7M24 14v4M24 30v4"),
    "chart": L("M6 6v36h36") + R(11, 26, 7, 16, 1) + R(21, 18, 7, 24, 1, "d") + R(31, 10, 7, 32, 1),
    "cart": P("M12 14h32l-5 18H17z") + L("M3 7h7l7 25") + C(20, 40, 3.5, "d") + C(36, 40, 3.5, "d"),
    "form": R(8, 4, 32, 40, 4, "w") + R(14, 11, 20, 6, 2) + R(14, 22, 20, 6, 2) + R(20, 34, 14, 5, 2, "d"),
    "copy": R(16, 4, 26, 32, 4) + R(6, 13, 26, 31, 4, "w") + L("M12 23h14M12 30h14M12 37h8"),
    "robot": R(9, 15, 30, 26, 7) + C(18, 26, 3.5, "w") + C(30, 26, 3.5, "w") + L("M18 34h12M24 15V8") + C(24, 6, 3, "d"),
    "wrench": P("M30 6a11 11 0 00-10 15L5 36l7 7 15-15a11 11 0 0015-13l-7 7-7-2-2-7z"),
    "flag": P("M12 7h26l-7 9 7 9H12z") + L("M12 4v40"),
    "truck": R(3, 13, 26, 21, 3) + P("M29 20h9l7 8v6H29z") + C(12, 36, 5, "w") + C(36, 36, 5, "w"),
    "plane": P("M21 5c2-3 4-3 6 0v13l18 11v5l-18-6v9l6 5v3l-9-3-9 3v-3l6-5v-9L3 34v-5l18-11z"),
    "hotel": R(9, 8, 30, 36, 3) + "".join(R(x, y, 6, 6, 1, "w") for x in (15, 27) for y in (14, 24)) + R(20, 35, 8, 9, 1, "d") + L("M4 44h40"),
    "car": P("M6 34v-9l6-11h24l6 11v9z") + L("M10 25h28") + C(14, 35, 5, "w") + C(34, 35, 5, "w"),
    "eye": P("M3 24C9 14 16 10 24 10s15 4 21 14c-6 10-13 14-21 14S9 34 3 24z") + C(24, 24, 8, "w") + C(24, 24, 3.5, "d"),
    "clock": C(24, 24, 19) + L("M24 12v13l9 5"),
    "layers": P("M24 6l20 10-20 10L4 16z") + L("M4 25l20 10 20-10M4 33l20 10 20-10"),
    "tree": L("M24 14v10M10 34V24h28v10") + R(17, 4, 14, 11) + R(3, 32, 14, 11, 3, "w") + R(31, 32, 14, 11, 3, "w"),
    "list": R(6, 6, 36, 36, 5, "w") + "".join(C(14, y, 2.5, "d") + L(f"M21 {y}h14") for y in (15, 24, 33)),
    "hub": L("M24 24L9 9M24 24L39 9M24 24L9 39M24 24l15 15") + "".join(C(x, y, 5, "w") for x in (9, 39) for y in (9, 39)) + C(24, 24, 11),
    "puzzle": P("M8 14h10c-3-10 14-10 11 0h11v10c10-3 10 14 0 11v8H8z"),
    "bolt": P("M27 3L9 27h13l-3 18 20-26H26z"),
    "question": C(24, 24, 19) + L("M18 19c0-9 13-8 12 0 0 5-6 5-6 11") + C(24, 36, 2, "d"),
    "check": C(24, 24, 19) + L("M14 25l7 7 14-15"),
    "cross": C(24, 24, 19) + L("M16 16l16 16M32 16L16 32"),
    "plus": C(24, 24, 19) + L("M24 14v20M14 24h20"),
    "scale": L("M24 8v34M14 42h20M8 13h32") + P("M2 27h16c0 9-16 9-16 0z") + P("M30 27h16c0 9-16 9-16 0z") + L("M10 13L2 27M10 13l8 14M38 13l-8 14M38 13l8 14"),
    "flask": P("M19 5h10v13l11 21c1 3-1 5-4 5H12c-3 0-5-2-4-5l11-21z", "w") + P("M14 30h20l6 11H8z") + L("M16 5h16"),
    "chip": R(11, 11, 26, 26, 4) + R(18, 18, 12, 12, 2, "w") + L("".join(f"M{v} 4v7M{v} 37v7M4 {v}h7M37 {v}h7" for v in (18, 30))),
    "palette": P("M24 5C12 5 4 13 4 24s9 19 19 19c6 0 3-6 6-9s15 2 15-10C44 13 36 5 24 5z") + C(14, 22, 3, "w") + C(23, 14, 3, "w") + C(33, 18, 3, "d"),
    "screen": R(4, 7, 40, 28, 4, "w") + R(9, 12, 30, 7, 2) + L("M9 26h18M16 43h16M24 35v8"),
    "save": P("M7 7h28l6 6v28H7z") + R(15, 7, 16, 11, 1, "w") + R(13, 26, 22, 15, 2, "w"),
    "undo": C(24, 24, 19) + L("M17 19h12a8 8 0 010 16h-7M22 13l-6 6 6 6"),
    "globe": C(24, 24, 19) + L("M5 24h38M24 5c-13 12-13 26 0 38 13-12 13-26 0-38"),
    "megaphone": P("M5 19h9l22-11v32L14 29H5z") + L("M14 30l4 12h7l-4-11M41 17c4 4 4 10 0 14"),
    "leaf": P("M42 6C20 6 8 16 8 30c0 4 2 8 4 10 2-12 10-20 20-24-9 7-15 15-16 26 16 3 28-9 26-36z"),
    "crown": P("M6 36L4 13l12 10 8-15 8 15 12-10-2 23z") + L("M7 42h34"),
    "bulb": P("M24 4a14 14 0 019 25c-3 3-3 5-3 7H18c0-2 0-4-3-7a14 14 0 019-25z") + L("M19 41h10M21 45h6"),
}


def icon(name, x=None, y=None, size=48, cls="ic"):
    pos = "" if x is None else f' x="{x:.1f}" y="{y:.1f}"'
    return f'<svg class="{cls}" viewBox="0 0 48 48" width="{size}" height="{size}"{pos} aria-hidden="true">{ICONS[name]}</svg>'



ICONS.update({
    "filter": P("M5 8h38L29 25v15l-10-5V25z") + L("M14 14h20"),
    "sort": R(5, 8, 24, 7, 2) + R(5, 20, 18, 7, 2) + R(5, 32, 12, 7, 2) + L("M38 8v31M32 33l6 7 6-7"),
    "calc": R(9, 4, 30, 40, 5) + R(14, 10, 20, 9, 2, "w") + "".join(C(x, y, 2.4, "d") for x in (17, 24, 31) for y in (27, 35)),
    "link": R(4, 17, 24, 14, 7) + R(20, 17, 24, 14, 7, "w") + L("M17 24h14"),
    "index": R(8, 6, 30, 36, 3, "w") + L("M14 15h16M14 23h16M14 31h10") + R(38, 9, 7, 8, 1, "d") + R(38, 20, 7, 8, 1) + R(38, 31, 7, 8, 1),
    "table": R(5, 9, 38, 30, 4, "w") + R(5, 9, 38, 9, 4) + L("M5 28h38M18 18v21M31 18v21"),
})


# OOP course icons
ICONS.update({
    "bank": P("M24 5L5 15h38z") + R(9, 19, 6, 17, 1, "w") + R(21, 19, 6, 17, 1, "w") + R(33, 19, 6, 17, 1, "w") + R(4, 38, 40, 6, 2, "d"),
    "blueprint": R(5, 8, 38, 32, 4, "w") + L("M5 18h38M16 18v22") + C(30, 29, 5) + L("M25 24l10 10"),
    "stamp": R(15, 5, 18, 16, 8) + R(10, 21, 28, 8, 2, "d") + R(6, 33, 36, 10, 3, "w"),
    "swap": L("M8 17h30M31 9l8 8-8 8M40 31H10M17 23l-8 8 8 8"),
    "family": C(24, 9, 5, "d") + L("M24 14v8M10 22h28M10 22v8M24 22v8M38 22v8") + R(4, 30, 12, 10, 3, "w") + R(18, 30, 12, 10, 3, "w") + R(32, 30, 12, 10, 3, "w"),
    "snow": L("M24 4v40M7 14l34 20M41 14L7 34") + C(24, 24, 5, "w"),
    "mask": P("M6 10c12 4 24 4 36 0v14c0 10-8 18-18 18S6 34 6 24z") + C(16, 22, 3, "w") + C(32, 22, 3, "w") + L("M17 32c4 4 10 4 14 0"),
})


# pharaonic icons (same 48x48 grid)
ICONS.update({
    "ankh": P("M24 22c-9 0-9-16 0-16s9 16 0 16z", "w") + L("M24 22v22M12 30h24"),
    "pyramid": P("M24 5L44 41H4z") + L("M24 5v36M14 23h20M9 32h30"),
    "obelisk": P("M24 3l5 9H19z", "d") + P("M19 12h10l3 32H16z") + L("M17 24h14"),
    "scarab": P("M24 14c8 0 12 8 12 16s-5 14-12 14-12-6-12-14 4-16 12-16z") + L("M24 14v30M15 27h18") + C(24, 10, 4, "d") + L("M12 24l-7-3M12 33l-7 3M36 24l7-3M36 33l7 3"),
    "papyrus": R(10, 8, 28, 32, 3, "w") + L("M16 17h16M16 24h16M16 31h10") + C(10, 8, 4) + C(38, 40, 4),
    "cartouche": R(6, 13, 32, 22, 11, "w") + L("M41 11v26") + C(16, 24, 2.4, "d") + C(24, 24, 2.4, "d") + C(32, 24, 2.4, "d"),
    "sun": C(24, 24, 9, "d") + L("M24 4v6M24 38v6M4 24h6M38 24h6M10 10l4 4M34 34l4 4M10 38l4-4M34 14l4-4"),
    "lotus": P("M24 41c-10 0-17-6-19-14 9 0 15 3 19 8 4-5 10-8 19-8-2 8-9 14-19 14z") + P("M24 35c-7-5-9-14 0-29 9 15 7 24 0 29z", "w"),
    "horus": P("M3 22C9 12 16 8 24 8s15 4 21 14c-6 8-13 12-21 12S9 30 3 22z") + C(24, 22, 7, "w") + C(24, 22, 3, "d") + L("M24 34v8l-8 4M30 33l9 9"),
})

SCENES = {}  # filled by the build from the lesson files

def bidi(text):
    """Keep English runs (with their brackets and signs) in left-to-right order inside Arabic."""
    if not re.search("[\u0621-\u064a]", text):
        return "ltr", text
    return "rtl", re.sub(r"[A-Za-z+(][A-Za-z0-9 ()+._]*[A-Za-z0-9()+]", lambda m: "\u2066" + m[0] + "\u2069", text)


KINDS = {"p": ("قبل", "المشكلة في صورة"), "s": ("بعد", "الحل في صورة"), "a": ("مثال", "من حياتنا"), "v": ("", "الفكرة في صورة")}


def scene(key):
    kind = key.rsplit(".", 1)[1]
    cols_s, edges_s, note = [x.strip() for x in SCENES[key].split(";;")]
    cols = [[n.split(":", 1) for n in re.split(r",\s*(?=[a-z]+:)", c.strip())] for c in cols_s.split("|")]
    edges = []
    for item in edges_s.split(","):
        pair, _, label = item.strip().partition(":")
        a, b = (int(v) - 1 for v in pair.split(">"))
        edges.append((a, b, label))

    W, GAP, H, VG, R_ = 128, 76, 112, 10, 36
    rows = max(map(len, cols))
    col_of = [ci for ci, col in enumerate(cols) for _ in col]
    back = any(col_of[a] - col_of[b] >= 2 for a, b, _ in edges)
    top = 62 if back else 8
    width = len(cols) * W + (len(cols) - 1) * GAP + 16
    height = rows * H + (rows - 1) * VG + top + 6
    nodes = []
    for ci, col in enumerate(cols):
        x = width - 8 - W - ci * (W + GAP)  # first column sits on the right, as Arabic reads
        start = top + (rows - len(col)) * (H + VG) / 2
        for ri, (name, label) in enumerate(col):
            nodes.append(dict(cx=x + W / 2, cy=start + ri * (H + VG) + R_, col=ci, icon=name, label=label))

    out = [f'<figure class="scene k-{kind}"><figcaption><b>{KINDS[kind][1]}</b>']
    if kind in "sa":
        out.append('<button class="play">شغّلها خطوة خطوة</button>')
    out.append(f'</figcaption><div class="stage" dir="rtl" tabindex="0"><svg viewBox="0 0 {width} {height:.0f}" style="max-width:{width}px" role="img" aria-label="{e(note)}">')
    labels = []
    for n, (a, b, label) in enumerate(edges):
        p, q = nodes[a], nodes[b]
        x1, y1, x2, y2 = p["cx"], p["cy"], q["cx"], q["cy"]
        if p["col"] - q["col"] >= 2:  # way back: arc over the top
            sy, ey = y1 - R_ - 2, y2 - R_ - 6
            ctrl = (x1 + x2) / 2, min(sy, ey) - 62
            d = f"M{x1} {sy}Q{ctrl[0]} {ctrl[1]} {x2} {ey}"
            mx, my = ctrl[0], (min(sy, ey) + ctrl[1]) / 2 + 4
            ex, ey_, ang = x2, ey, math.atan2(ey - ctrl[1], x2 - ctrl[0])
        else:
            ang = math.atan2(y2 - y1, x2 - x1)
            sx, sy = x1 + (R_ + 6) * math.cos(ang), y1 + (R_ + 6) * math.sin(ang)
            ex, ey_ = x2 - (R_ + 8) * math.cos(ang), y2 - (R_ + 8) * math.sin(ang)
            d = f"M{sx:.1f} {sy:.1f}L{ex:.1f} {ey_:.1f}"
            mx, my = (sx + ex) / 2, (sy + ey_) / 2
        head = " ".join(f"{ex - l * math.cos(ang) - s * math.sin(ang):.1f},{ey_ - l * math.sin(ang) + s * math.cos(ang):.1f}"
                        for l, s in ((-2, 0), (10, 6), (10, -6)))
        out.append(f'<g class="link" data-n="{n}" data-to="{b}"><path d="{d}"/><polygon points="{head}"/></g>')
        if label:
            w = len(label) * 7.6 + 16
            labels.append(f'<g class="tag"><rect x="{mx - w / 2:.1f}" y="{my - 11:.1f}" width="{w:.1f}" height="22" rx="11"/>'
                          f'<text x="{mx:.1f}" y="{my + 4.5:.1f}" direction="{bidi(label)[0]}">{e(bidi(label)[1])}</text></g>')
    for i, n in enumerate(nodes):
        cx, cy = n["cx"], n["cy"]
        out.append(f'<g class="node" data-i="{i}"><circle cx="{cx}" cy="{cy}" r="{R_}"/>{icon(n["icon"], cx - 23, cy - 23, 46)}')
        for k, part in enumerate(n["label"].split("/")):
            out.append(f'<text x="{cx}" y="{cy + R_ + 18 + k * 17}" direction="{bidi(part)[0]}">{e(bidi(part)[1])}</text>')
        out.append("</g>")
    out += labels
    out.append(f"</svg></div><p>{e(bidi(note)[1])}</p></figure>")
    return "".join(out)


POINT_ART = {}  # "course/slug.section.N" -> "icon:label > icon:label, icon"


def _est(label):
    """Rough pixel width of one label line at 11px."""
    return sum(7.2 if "\u0621" <= ch <= "\u064a" else 6.3 if ch.isupper() else 5.9 for ch in label if ch not in "\u2066\u2069")


def strip(key):
    """A small vector strip that draws one point: icons joined by arrows (>) or sitting side by side (,)."""
    parts = re.split(r"\s*([>,])\s+", POINT_ART[key].strip())
    nodes, seps = [], []
    for i, tok in enumerate(parts):
        if i % 2:
            seps.append(tok)
        else:
            name, _, label = tok.partition(":")
            nodes.append((name.strip(), [x.strip() for x in label.split("/")] if label else []))
    R_, GAP_A, GAP_C, PAD = 22, 26, 10, 4
    lines = max(len(l) for _, l in nodes)
    h = PAD * 2 + 2 * R_ + (lines * 13 + 6 if lines else 0)
    widths = [max(2 * R_ + 8, *(_est(x) + 8 for x in l)) for _, l in nodes]
    total = sum(widths) + sum(GAP_A if s_ == ">" else GAP_C for s_ in seps) + 2 * PAD
    out, x = [], total - PAD  # first node on the right, as Arabic reads
    arrows = []
    for i, ((name, label), w) in enumerate(zip(nodes, widths)):
        cx, cy = x - w / 2, PAD + R_
        out.append(f'<g class="n"><circle cx="{cx:.1f}" cy="{cy}" r="{R_}"/>{icon(name, cx - 14, cy - 14, 28)}')
        for k, part in enumerate(label):
            out.append(f'<text x="{cx:.1f}" y="{PAD + 2 * R_ + 15 + k * 13}" direction="{bidi(part)[0]}">{e(bidi(part)[1])}</text>')
        out.append("</g>")
        x -= w
        if i < len(seps):
            gap = GAP_A if seps[i] == ">" else GAP_C
            if seps[i] == ">":
                ax = x - gap / 2
                arrows.append(f'<g class="a"><path d="M{ax + 7:.1f} {cy}H{ax - 7:.1f}"/><path d="M{ax - 2:.1f} {cy - 5}l-5 5 5 5"/></g>')
            x -= gap
    svg = (f'<svg viewBox="0 0 {total:.0f} {h}" width="{total:.0f}" height="{h}" aria-hidden="true">'
           + "".join(arrows) + "".join(out) + "</svg>")
    return f'<span class="pa">{svg}</span>', total


def emblem(spec, fam, size=120):
    """One illustration per pattern: a main icon with helpers, laid out to suggest how the pattern works."""
    layout, main, sats = [x.strip() for x in spec.split("|")]
    sats = [x for x in sats.split(",") if x]
    lines, nodes, extra = [], [], []

    def node(name, cx, cy, s, pad=6):
        nodes.append(f'<circle class="eb" cx="{cx:.1f}" cy="{cy:.1f}" r="{s / 2 + pad:.1f}"/>' + icon(name, cx - s / 2, cy - s / 2, s))

    def line(x1, y1, x2, y2, arrow=False):
        lines.append(f'<path class="ln" d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}"/>')
        if arrow:
            a = math.atan2(y2 - y1, x2 - x1)
            pts = " ".join(f"{x2 - l * math.cos(a) - w * math.sin(a):.1f},{y2 - l * math.sin(a) + w * math.cos(a):.1f}" for l, w in ((0, 0), (6, 4), (6, -4)))
            lines.append(f'<polygon class="ah" points="{pts}"/>')

    n = len(sats)
    if layout in ("fan", "funnel"):
        top = layout == "fan"
        my, sy = (34, 90) if top else (86, 30)
        xs = {1: [60], 2: [36, 84], 3: [22, 60, 98]}[n]
        for x in xs:
            line(60, my + (24 if top else -24), x, sy + (-17 if top else 17))
        node(main, 60, my, 38)
        for x, name in zip(xs, sats):
            node(name, x, sy, 26)
    elif layout in ("chain", "pair"):
        seq = [main, *sats] if layout == "chain" else [sats[0], main, sats[1]]
        gap = 41 if len(seq) == 3 else 52
        xs = [60 + (len(seq) - 1) / 2 * gap - i * gap for i in range(len(seq))]  # first on the right
        for a, b in zip(xs, xs[1:]):
            line(a - 16, 60, b + 16, 60, arrow=layout == "chain")
        for x, name in zip(xs, seq):
            node(name, x, 60, 22, 5)
    elif layout == "hub":
        pos = {2: [(24, 28), (96, 92)], 3: [(60, 20), (24, 94), (96, 94)], 4: [(26, 26), (94, 26), (26, 94), (94, 94)]}[n]
        for x, y in pos:
            line(60, 60, x, y)
        node(main, 60, 60, 34)
        for (x, y), name in zip(pos, sats):
            node(name, x, y, 24)
    elif layout == "rings":
        extra += ['<circle class="rg" cx="60" cy="60" r="52"/>', '<circle class="rg" cx="60" cy="60" r="43"/>']
        node(main, 60, 60, 42)
        if sats:
            node(sats[0], 94, 94, 24)
    elif layout == "stack":
        for k, d in ((2, 10), (1, 5)):
            extra.append(f'<rect class="bk{k}" x="{34 - d + 12}" y="{34 - d + 12}" width="52" height="52" rx="14" transform="translate({-d} {-d})"/>')
        node(main, 60, 60, 36)
        if sats:
            node(sats[0], 94, 94, 24)
    elif layout == "loop":
        extra.append('<circle class="rg lp" cx="60" cy="60" r="46"/><polygon class="ah" points="106,60 98,52 98,68"/>')
        node(main, 60, 60, 34)
        for k, name in enumerate(sats):
            a = -math.pi / 2 + 2 * math.pi * k / n
            node(name, 60 + 46 * math.cos(a), 60 + 46 * math.sin(a), 22)
    return (f'<svg class="tile emb {fam}" viewBox="0 0 120 120" width="{size}" height="{size}" aria-hidden="true">'
            f'<circle class="bg" cx="60" cy="60" r="58"/>' + "".join(extra) + "".join(lines) + "".join(nodes) + "</svg>")


# the first matching word decides which drawing goes beside a point
WORDS_SQL = [
    (r"index|EXPLAIN|فهرس", "index"), (r"lock|FOR UPDATE|password|صلاحي|أمان|GRANT", "lock"),
    (r"JOIN|ربط|الربط|ON ", "link"), (r"ORDER BY|ترتيب|رتّب|ترتّب", "sort"), (r"WHERE|HAVING|فلتر|شرط|الشرط", "filter"),
    (r"SUM|COUNT|AVG|aggregate|مجموع|المتوسط|احسب", "calc"), (r"GROUP|PARTITION|مجموعة|المجموعات", "layers"),
    (r"COMMIT|ROLLBACK|transaction", "undo"), (r"NULL|مجهول", "question"), (r"DELETE|DROP|مسح|امسح", "cross"),
    (r"report|dashboard|reports", "chart"), (r"تاريخ|DATE|وقت|شهر|يوم", "clock"), (r"فلوس|FLOAT|DECIMAL|سعر", "coin"),
    (r"test|جرّب|اختبر", "flask"), (r"شجر|recursive|الهياكل|CTE", "tree"), (r"application|كود|الكود|PHP", "code"),
    (r"table|column|row", "table"), (r"user|مستخدم|عميل|العملاء", "user"),
]


WORDS_PATTERNS = [
    (r"test|mock", "flask"), (r"memory|الـ memory", "chip"), (r"cache|snapshot|save|تحفظ|يحفظ|احفظ", "save"), (r"undo|restore", "undo"),
    (r"log|logger", "file"), (r"queue|job|list|array", "list"), (r"private|permission|encapsulation", "lock"),
    (r"tree|hierarchy|inheritance", "tree"), (r"interface", "puzzle"), (r"factory", "factory"), (r"runtime|delay|lazy|time", "clock"),
    (r"library|plugin|provider|API", "plug"), (r"payment|market|store|price|سعر|total|خصم", "coin"), (r"client|caller|user|sales", "user"),
    (r"loop|foreach|iterator", "undo"), (r"layer|decorator", "layers"), (r"`if|switch|match|validation|check", "question"),
    (r"event|subscribe|notification|hook", "bell"), (r"command|method|function", "gear"), (r"object|class|product|instance", "box"),
    (r"algorithm|strategy", "puzzle"), (r"service|system", "hub"), (r"coupling|dependency", "hub"), (r"code|كود", "code"),
]
WORDS_REFACTORING = [
    (r"test|اختبار|تست|behavior|نفس النتيجة|output", "flask"), (r"switch|if|else|شرط|الشروط|conditional", "question"),
    (r"duplicate|تكرار|متكرر|copy|نسخ", "copy"), (r"parameter|param|arguments|وسيط", "list"), (r"class|كلاس|object", "box"),
    (r"magic|رقم|number|constant|ثابت", "coin"), (r"method|function|دالة", "gear"), (r"name|اسم|أسامي|variable", "key"),
    (r"move|انقل|نقل", "truck"), (r"data|بيانات", "db"), (r"long|طويل", "list"), (r"early|guard|return", "shield"),
    (r"commit|git|حفظ", "save"), (r"polymorph|subclass|interface", "puzzle"), (r"read|قراءة|يقرا|يفهم", "eye"),
    (r"code|كود", "code"), (r"coupling|dependency", "hub"),
]
WORDS_OOP = [
    (r"private|encapsul|hidden|مخفي|بيحمي|حماية", "lock"), (r"test|اختبار|mock", "flask"), (r"interface|contract|عقد", "puzzle"),
    (r"abstract|abstraction|تجريد", "layers"), (r"inherit|extends|parent|child|وراثة|subclass|base class", "tree"),
    (r"polymorph|override|overload|أشكال", "hub"), (r"constructor|new |ينشئ|بيعمل object|create", "factory"),
    (r"static|shared|مشترك", "globe"), (r"exception|error|throw|خطأ|فشل", "bolt"), (r"immutab|ثابت|مبيتغيرش", "shield"),
    (r"enum|قيم محددة|constants|ثوابت", "list"), (r"inject|dependency|اعتماد", "plug"), (r"generic|نوع|type", "box"),
    (r"money|price|سعر|فلوس|coin|balance|رصيد", "coin"), (r"user|customer|عميل|مستخدم", "user"), (r"method|function|دالة", "gear"),
    (r"property|attribute|field|خاصية|بيانات", "table"), (r"class|كلاس|object|أوبجكت", "box"), (r"code|كود", "code"),
]
WORDS = WORDS_SQL
ACTIVE = {"words": WORDS_SQL}


def use_words(name):
    ACTIVE["words"] = {"sql": WORDS_SQL, "patterns": WORDS_PATTERNS, "refactoring": WORDS_REFACTORING, "oop": WORDS_OOP}[name]


DEFAULT = {"use": "check", "avoid": "cross", "pros": "bolt", "cons": "scale", "steps": "gear", "walk": "eye", "parts": "box", "text": "bulb"}


SPARE = ("bulb", "flag", "key", "leaf", "eye", "wrench", "layers", "puzzle")


def pick(text, kind, used=()):
    """A drawing that fits the words, without repeating one inside the same list."""
    matches = [name for pattern, name in ACTIVE["words"] if re.search(pattern, text, re.I)]
    return next(n for n in (*matches, DEFAULT[kind], *SPARE) if n not in used)
