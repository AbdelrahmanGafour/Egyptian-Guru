"""Cartoon scenes for the home page: one per course, drawn as inline SVG, in the logo's pharaonic palette.

Style: thick navy outline, flat fills, a floor shadow, and the site's mascot (cropped from the logo) as the character.
Everything here is made from simple shapes.
"""
import math
from visuals import icon

O = "#2b1a16"  # outline (kohl)
GOLD, SAND, PAPER, TERRA, LAPIS, TURQ, MALA = "#e8a945", "#f2d8a4", "#fff1c9", "#c85338", "#1d4f9c", "#2fb5b0", "#138a72"
PURPLE = "#6b3fa0"


def _r(x, y, w, h, fill, rx=7, sw=3, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{O}" stroke-width="{sw}" stroke-linejoin="round" {extra}/>'


def _c(x, y, r, fill, sw=3):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{O}" stroke-width="{sw}"/>'


def _p(d, fill="none", sw=3, extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{O}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'


def _shadow(cx, cy, rx, ry=16):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{O}" opacity=".12"/>'


def _star(x, y, s, fill="#ffd45c"):
    d = f"M{x} {y - s}L{x + s * .3} {y - s * .3}L{x + s} {y}L{x + s * .3} {y + s * .3}L{x} {y + s}L{x - s * .3} {y + s * .3}L{x - s} {y}L{x - s * .3} {y - s * .3}Z"
    return _p(d, fill, 2)


def _gear(cx, cy, r, teeth, fill):
    pts = []
    for k in range(teeth):
        a = 2 * math.pi * k / teeth
        w_in, w_out = math.pi / teeth * 0.8, math.pi / teeth * 0.45
        for ang, rad in ((a - w_in, r * .82), (a - w_out, r), (a + w_out, r), (a + w_in, r * .82)):
            pts.append(f"{cx + rad * math.cos(ang):.1f},{cy + rad * math.sin(ang):.1f}")
    return (f'<polygon points="{" ".join(pts)}" fill="{fill}" stroke="{O}" stroke-width="3" stroke-linejoin="round"/>'
            + _c(cx, cy, r * .32, "#fff"))


def _mascot(x, y, w, base, flip=False):
    """The logo's raccoon without the lettering: the top 204 px of the 200x277 logo."""
    h = w * 1.02
    tr = f' transform="translate({2 * x + w} 0) scale(-1 1)"' if flip else ""
    return (f'<svg x="{x}" y="{y}" width="{w}" height="{h:.0f}" viewBox="0 0 200 204"{tr} overflow="hidden">'
            f'<image href="{base}assets/logo.png" width="200" height="277"/></svg>')


def _bubble(x, y, w, h, text, tail_x, tail_y, size=15, mono=True):
    fam = "JetMono,monospace" if mono else "inherit"
    return (_r(x, y, w, h, "#fff", 14)
            + _p(f"M{x + w * .3} {y + h - 1}L{tail_x} {tail_y}L{x + w * .5} {y + h - 1}", "#fff")
            + f'<rect x="{x + w * .3 + 2}" y="{y + h - 4}" width="{w * .2 - 4}" height="6" fill="#fff"/>'
            + f'<text x="{x + w / 2}" y="{y + h / 2 + size * .35}" text-anchor="middle" direction="ltr" font-family="{fam}" font-weight="700" font-size="{size}" fill="{O}">{text}</text>')


def _banner(text, fill, w):
    """Ribbon with the course name, above the scene."""
    x = 230 - w / 2
    return (_p(f"M{x - 22} -22L{x + 6} -22L{x + 6} -4L{x - 22} -4L{x - 10} -13Z", "#d9a24a", 3)
            + _p(f"M{x + w + 22} -22L{x + w - 6} -22L{x + w - 6} -4L{x + w + 22} -4L{x + w + 10} -13Z", "#d9a24a", 3)
            + _r(x, -34, w, 40, fill, 12, 3)
            + f'<text x="230" y="-6" text-anchor="middle" direction="ltr" font-family="Baloo,sans-serif" font-weight="700" font-size="25" fill="#fff9ea" stroke="{O}" stroke-width="5" paint-order="stroke" stroke-linejoin="round">{text}</text>')


def _svg(body, label, title="", fill=LAPIS, w=250):
    return (f'<svg class="cartoon" viewBox="0 -48 460 368" role="img" aria-label="{label}">'
            f'<ellipse cx="230" cy="160" rx="222" ry="150" class="cartoon-bg"/>{body}{_banner(title, fill, w) if title else ""}</svg>')


def _capstone(cx, base_y, w, h):
    """A golden pyramidion with a little sun."""
    return (_p(f"M{cx - w / 2} {base_y}L{cx} {base_y - h}L{cx + w / 2} {base_y}Z", GOLD)
            + _p(f"M{cx} {base_y - h}V{base_y}", "none", 2, 'opacity=".35"') + _c(cx, base_y - h - 9, 5, "#fff6dc", 2))


def patterns(base=""):
    b = [_shadow(230, 292, 190)]
    # papyrus scroll with a UML diagram
    b.append(_r(150, 52, 190, 136, "#b8864a", 8, 0, 'transform="translate(7 8)" opacity=".25"'))
    b.append(_r(150, 52, 190, 136, PAPER, 8))
    b.append(_r(140, 38, 210, 22, GOLD, 11) + _r(140, 178, 210, 22, GOLD, 11))
    b.append(_p("M154 38V28M336 38V28", "none", 3))
    b.append(_p("M245 94V106M245 106H200V120M245 106H290V120", "none", 3))
    b.append(_p("M245 94l-7 -11h14z", "#fff", 2))
    b.append(_r(218, 70, 54, 22, "#bcd2f6", 4, 2.5))
    b.append(_r(172, 120, 56, 24, "#bcd2f6", 4, 2.5))
    b.append(_r(262, 120, 56, 24, "#fbd98a", 4, 2.5))
    b.append(_p("M180 154H218M270 154H310", "none", 3, 'stroke-dasharray="6 5"'))
    b.append(_c(168, 98, 6, TERRA, 2) + _c(322, 98, 6, LAPIS, 2))
    # a stepped pyramid built from colored puzzle blocks
    for i, (w, y, fill) in enumerate(((112, 254, LAPIS), (88, 222, TURQ), (64, 190, GOLD), (40, 158, TERRA))):
        cx = 392
        b.append(_c(cx - w / 4, y - 2, 6, fill, 2.5))
        b.append(_r(cx - w / 2, y, w, 32, fill, 5))
        b.append(_p(f"M{cx - w / 2 + 10} {y + 16}H{cx - w / 2 + 26}", "none", 3, 'stroke="#fff" opacity=".7"'))
    b.append(_capstone(392, 156, 40, 30))
    # sun disc gear and a small gear
    b.append(_c(88, 70, 40, "#ffe9a8", 0) + _gear(88, 70, 28, 9, GOLD))
    b.append(_gear(142, 20, 17, 7, TURQ))
    b.append(_mascot(14, 142, 142, base))
    b.append(_star(60, 126, 11))
    b.append(_star(436, 70, 9, TURQ))
    b.append(_star(300, 20, 8, TERRA))
    return _svg("".join(b), "رسمة كارتون: بردية فيها UML وهرم من قطع البازل", "Design Patterns", LAPIS, 250)


def sql(base=""):
    def cyl(cx, y, w, h, body, top):
        rx, ry = w / 2, 15
        s = _p(f"M{cx - rx} {y + ry}V{y + h - ry}A{rx} {ry} 0 0 0 {cx + rx} {y + h - ry}V{y + ry}Z", body)
        s += f'<ellipse cx="{cx}" cy="{y + ry}" rx="{rx}" ry="{ry}" fill="{top}" stroke="{O}" stroke-width="3"/>'
        s += _p(f"M{cx - rx + 14} {y + h - ry + 4}A{rx - 14} {ry - 4} 0 0 0 {cx + rx - 14} {y + h - ry + 4}", "none", 2, 'opacity=".25"')
        s += _c(cx + rx - 28, y + h / 2 + 4, 5, GOLD, 2) + _c(cx + rx - 44, y + h / 2 + 4, 5, "#fff", 2)
        return s

    b = [_shadow(230, 294, 190)]
    b.append(cyl(358, 190, 124, 86, "#0e6b58", "#4fd1b1"))
    b.append(cyl(358, 128, 124, 80, "#138a72", "#6fe0c4"))
    b.append(cyl(358, 74, 124, 74, "#19a285", "#9af0d8"))
    b.append(_capstone(358, 92, 78, 46))
    # sandstone tablet table, with a hard pop-shadow
    b.append(_r(158, 128, 150, 118, O, 10, 0))
    b.append(_r(150, 120, 150, 118, SAND, 10))
    b.append(_r(150, 120, 150, 26, LAPIS, 10))
    b.append(_r(150, 134, 150, 12, LAPIS, 0, 0))
    b.append(_r(168, 135, 14, 10, "#fff6dc", 2, 0) + _r(218, 135, 14, 10, "#fff6dc", 2, 0) + _r(268, 135, 14, 10, "#fff6dc", 2, 0))
    for i, y in enumerate((160, 184, 208)):
        fill = "#fbd98a" if i == 1 else PAPER
        b.append(f'<rect x="156" y="{y}" width="138" height="22" rx="4" fill="{fill}" stroke="{O}" stroke-width="2"/>')
        b.append(_r(168, y + 8, 14, 6, O, 2, 0) + _r(218, y + 8, 14, 6, O, 2, 0) + _r(268, y + 8, 14, 6, O, 2, 0))
    b.append(_p("M200 146V230M250 146V230", "none", 2, 'opacity=".3"'))
    # data flowing from the tablet to the database
    b.append(_p("M232 112Q268 44 310 58", "none", 4, 'stroke-dasharray="2 9"'))
    b.append(_p("M298 44L316 58L296 72", "none", 4))
    # magnifier
    b.append(_c(186, 262, 28, "#e8f6ff", 4) + _p("M206 282L232 308", "none", 9))
    b.append(_p("M170 252Q176 242 188 240", "none", 3, 'stroke="#fff"'))
    b.append(_mascot(8, 140, 138, base))
    b.append(_bubble(10, 40, 128, 50, "SELECT *", 70, 140))
    b.append(_star(300, 24, 9, "#9af0d8"))
    b.append(_star(436, 40, 8))
    b.append(_star(150, 108, 7, TERRA))
    return _svg("".join(b), "رسمة كارتون: برج قاعدة بيانات بقمة هرم ولوح حجري", "SQL From Zero", MALA, 250)


def refactoring(base=""):
    b = [_shadow(230, 294, 190)]
    # the mess on the left: tilted sandstone blocks and a tangle
    for x, y, w, h, rot, fill in ((34, 214, 82, 38, -16, "#e49b86"), (84, 160, 70, 34, 24, SAND),
                                  (22, 150, 62, 32, -38, "#f3c06a"), (70, 236, 84, 32, 7, "#d8bf94"),
                                  (118, 205, 60, 30, -52, TERRA)):
        b.append(_r(x, y, w, h, fill, 6, 3, f'transform="rotate({rot} {x + w / 2} {y + h / 2})"'))
    b.append(_p("M26 140C70 92 62 196 150 152S104 112 160 196", "none", 4, 'stroke="#b8412b"'))
    b.append(_c(52, 112, 14, "#fff") + f'<text x="52" y="118" text-anchor="middle" font-weight="700" font-size="18" fill="{O}">?!</text>')
    # the golden wrench badge in the middle
    b.append(_c(232, 118, 36, GOLD, 4))
    b.append(f'<g transform="translate(206 92)">{icon("wrench", 0, 0, 52)}</g>')
    b.append(_p("M170 118H190M274 118H292", "none", 4))
    b.append(_p("M282 104L298 118L282 132", "none", 4))
    # the tidy stepped pyramid on the right
    for i, (w, y, fill) in enumerate(((128, 232, "#e8731a"), (104, 196, "#f08f3a"), (80, 160, "#f5ab5c"), (56, 124, "#fac27e"))):
        cx = 380
        b.append(_r(cx - w / 2, y, w, 34, fill, 6))
        b.append(_p(f"M{cx - w / 2 + 12} {y + 17}H{cx - w / 2 + 34}", "none", 3, 'stroke="#fff"'))
        b.append(_c(cx + w / 2 - 14, y + 17, 5, "#fff", 2))
    b.append(_capstone(380, 122, 46, 34))
    b.append(_c(436, 90, 20, "#7bd88f", 4))
    b.append(f'<g transform="translate(424 78)">{icon("check", 0, 0, 24)}</g>')
    b.append(_mascot(160, 168, 128, base))
    b.append(_star(150, 72, 9, "#fff"))
    b.append(_star(300, 20, 10))
    b.append(_star(440, 180, 8, "#7bd88f"))
    return _svg("".join(b), "رسمة كارتون: كود متلخبط بيتحول لهرم مترتب", "Refactoring", TERRA, 220)


def _cube(x, y, s, fill, top):
    """A little isometric cube: one object stamped out of the class."""
    d = s * 0.38
    return (_p(f"M{x} {y}L{x + d} {y - d}H{x + s + d}L{x + s} {y}Z", top)
            + _p(f"M{x + s} {y}L{x + s + d} {y - d}V{y + s - d}L{x + s} {y + s}Z", fill, 3, 'opacity=".85"')
            + _r(x, y, s, s, fill, 4))


def _t(x, y, text, size=13, fill=O, anchor="middle"):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" direction="ltr" font-family="JetMono,monospace" '
            f'font-weight="700" font-size="{size}" fill="{fill}">{text}</text>')


def oop(base=""):
    b = [_shadow(230, 292, 190)]
    # the class: a blueprint card with name, fields and methods
    b.append(_r(168, 56, 170, 150, "#b8864a", 8, 0, 'transform="translate(7 8)" opacity=".25"'))
    b.append(_r(168, 56, 170, 150, PAPER, 8))
    b.append(_r(168, 56, 170, 32, PURPLE, 8) + _r(168, 76, 170, 12, PURPLE, 0, 0))
    b.append(_t(253, 78, "class Car", 16, "#fff9ea"))
    b.append(_r(182, 100, 142, 24, "#e7dcf7", 4, 2.5) + _t(253, 117, "color, speed", 12))
    b.append(_r(182, 132, 142, 24, "#fbd98a", 4, 2.5) + _t(253, 149, "drive()", 12))
    b.append(_r(182, 164, 142, 24, "#bcd2f6", 4, 2.5) + _t(253, 181, "stop()", 12))
    # three objects stamped from it
    for y, fill, top in ((86, TERRA, "#e89a86"), (158, TURQ, "#8fe0dc"), (230, GOLD, "#f6cf86")):
        b.append(_cube(384, y, 38, fill, top))
    b.append(_p("M346 110Q360 100 380 100M346 130Q364 150 380 170M346 150Q364 210 380 242", "none", 3, 'stroke-dasharray="2 8"'))
    b.append(_gear(120, 24, 17, 7, TURQ))
    b.append(_mascot(14, 142, 142, base))
    b.append(_bubble(10, 52, 128, 50, "new Car()", 70, 150))
    b.append(_star(300, 20, 9, TERRA))
    b.append(_star(440, 40, 9))
    b.append(_star(150, 250, 7, TURQ))
    return _svg("".join(b), "رسمة كارتون: class على هيئة كارت تصميم بيطلّع ثلاث objects", "OOP", PURPLE, 150)


SCENES = {"patterns": patterns, "sql": sql, "refactoring": refactoring, "oop": oop}
