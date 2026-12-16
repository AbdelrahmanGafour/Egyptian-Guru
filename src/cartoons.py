"""Original cartoon scenes for the home page: one per course, drawn as inline SVG.

Style: thick navy outline, flat fills, a floor shadow, and the site's mascot (cropped from the logo) as the character.
Everything here is original artwork made from simple shapes.
"""
import math
from visuals import icon

O = "#1f2a44"  # outline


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


def _svg(body, label):
    return (f'<svg class="cartoon" viewBox="0 0 460 320" role="img" aria-label="{label}">'
            f'<ellipse cx="230" cy="160" rx="222" ry="150" class="cartoon-bg"/>{body}</svg>')


def patterns(base=""):
    b = [_shadow(230, 292, 190)]
    # blueprint board on a tripod
    b.append(_p("M240 172L196 276M240 172L284 276M240 172L240 266", "none", 5))
    b.append(_r(140, 38, 200, 138, "#fff", 10))
    b.append(_r(140, 38, 200, 20, "#2b4a9b", 10))
    b.append(_r(140, 50, 200, 8, "#2b4a9b", 0, 0))
    for x in (158, 174, 190):
        b.append(f'<circle cx="{x}" cy="48" r="3" fill="#fff"/>')
    b.append(_p("M240 92V108M240 108H196V120M240 108H284V120", "none", 3))
    b.append(_p("M240 92l-7 -12h14z", "#fff", 2))
    b.append(_r(214, 64, 52, 20, "#cfe0ff", 4, 2.5))
    b.append(_r(168, 120, 56, 22, "#cfe0ff", 4, 2.5))
    b.append(_r(256, 120, 56, 22, "#ffe08a", 4, 2.5))
    b.append(_p("M176 152H216M264 152H304", "none", 3, 'stroke-dasharray="6 5"'))
    # stack of jigsaw blocks
    b.append(_c(396, 160, 13, "#ff8a7a"))
    b.append(_r(370, 160, 54, 44, "#ff8a7a"))
    b.append(_c(362, 232, 12, "#6aa6ff"))
    b.append(_r(362, 205, 78, 50, "#6aa6ff"))
    b.append(_r(346, 255, 92, 32, "#ffd45c"))
    b.append(_p("M372 266V276M388 266V276M404 266V276", "none", 3))
    b.append(_c(344, 150, 11, "#7bd88f"))
    # gears
    b.append(_gear(98, 84, 34, 9, "#ffd45c"))
    b.append(_gear(150, 22, 20, 7, "#cfe0ff"))
    # mascot with a speech bubble
    b.append(_mascot(14, 142, 142, base))
    b.append(_star(60, 126, 11))
    b.append(_star(430, 100, 9, "#7bd88f"))
    b.append(_star(300, 20, 8, "#ff8a7a"))
    return _svg("".join(b), "رسمة كارتون: لوح تصميم وقطع بازل وروبوت")


def sql(base=""):
    def cyl(cx, y, w, h, body, top):
        rx, ry = w / 2, 15
        s = _p(f"M{cx - rx} {y + ry}V{y + h - ry}A{rx} {ry} 0 0 0 {cx + rx} {y + h - ry}V{y + ry}Z", body)
        s += f'<ellipse cx="{cx}" cy="{y + ry}" rx="{rx}" ry="{ry}" fill="{top}" stroke="{O}" stroke-width="3"/>'
        s += _p(f"M{cx - rx + 14} {y + h - ry + 4}A{rx - 14} {ry - 4} 0 0 0 {cx + rx - 14} {y + h - ry + 4}", "none", 2, 'opacity=".25"')
        s += _c(cx + rx - 28, y + h / 2 + 4, 5, "#ffd45c", 2) + _c(cx + rx - 44, y + h / 2 + 4, 5, "#fff", 2)
        return s

    b = [_shadow(230, 294, 190)]
    b.append(cyl(358, 190, 124, 86, "#2f7d32", "#5fd39c"))
    b.append(cyl(358, 128, 124, 80, "#3f9a4a", "#7bd88f"))
    b.append(cyl(358, 64, 124, 80, "#52b35e", "#9be8aa"))
    # table card with a hard pop-shadow
    b.append(_r(158, 128, 150, 118, O, 10, 0))
    b.append(_r(150, 120, 150, 118, "#fff", 10))
    b.append(_r(150, 120, 150, 26, "#2f7d32", 10))
    b.append(_r(150, 134, 150, 12, "#2f7d32", 0, 0))
    for i, y in enumerate((160, 184, 208)):
        fill = "#ffe08a" if i == 1 else "#fff"
        b.append(f'<rect x="156" y="{y}" width="138" height="22" rx="4" fill="{fill}" stroke="{O}" stroke-width="2"/>')
        b.append(_p(f"M166 {y + 11}H196M214 {y + 11}H236M254 {y + 11}H278", "none", 3))
    b.append(_p("M200 146V230M250 146V230", "none", 2, 'opacity=".35"'))
    # data flowing from the table to the database
    b.append(_p("M232 112Q268 44 310 56", "none", 4, 'stroke-dasharray="2 9"'))
    b.append(_p("M298 42L316 56L296 70", "none", 4))
    # magnifier
    b.append(_c(186, 262, 28, "#e8f6ff", 4) + _p("M206 282L232 308", "none", 9))
    b.append(_p("M170 252Q176 242 188 240", "none", 3, 'stroke="#fff"'))
    # mascot and "SELECT *"
    b.append(_mascot(8, 140, 138, base))
    b.append(_bubble(10, 40, 128, 50, "SELECT *", 70, 140))
    b.append(_star(300, 24, 9, "#9be8aa"))
    b.append(_star(436, 40, 8))
    b.append(_star(150, 108, 7, "#ff8a7a"))
    return _svg("".join(b), "رسمة كارتون: قاعدة بيانات وجدول وعدسة مكبرة")


def refactoring(base=""):
    b = [_shadow(230, 294, 190)]
    # the mess on the left: tilted blocks and a tangle
    for x, y, w, h, rot, fill in ((34, 214, 82, 38, -16, "#f28b82"), (84, 160, 70, 34, 24, "#cfd8e3"),
                                  (22, 150, 62, 32, -38, "#ffb86b"), (70, 236, 84, 32, 7, "#b8c4d6"),
                                  (118, 205, 60, 30, -52, "#ff8a7a")):
        b.append(_r(x, y, w, h, fill, 6, 3, f'transform="rotate({rot} {x + w / 2} {y + h / 2})"'))
    b.append(_p("M26 140C70 92 62 196 150 152S104 112 160 196", "none", 4, 'stroke="#d64545"'))
    b.append(_c(52, 112, 14, "#fff") + f'<text x="52" y="118" text-anchor="middle" font-weight="700" font-size="18" fill="{O}">?!</text>')
    # the wrench badge in the middle
    b.append(_c(232, 118, 36, "#ffd45c", 4))
    b.append(f'<g transform="translate(206 92)">{icon("wrench", 0, 0, 52)}</g>')
    b.append(_p("M170 118H190M274 118H292", "none", 4))
    b.append(_p("M282 104L298 118L282 132", "none", 4))
    # the neat stack on the right
    for i, (y, fill) in enumerate(((84, "#ffb86b"), (126, "#ff9f43"), (168, "#fb8a2e"), (210, "#e8731a"))):
        b.append(_r(318, y, 118, 34, fill, 8))
        b.append(_p(f"M334 {y + 17}H368", "none", 3, 'stroke="#fff"'))
        b.append(_c(412, y + 17, 6, "#fff", 2))
    b.append(_c(378, 60, 22, "#7bd88f", 4))
    b.append(f'<g transform="translate(364 46)">{icon("check", 0, 0, 28)}</g>')
    # mascot in the middle
    b.append(_mascot(160, 168, 128, base))
    b.append(_star(150, 72, 9, "#fff"))
    b.append(_star(300, 20, 10))
    b.append(_star(440, 150, 8, "#7bd88f"))
    return _svg("".join(b), "رسمة كارتون: كود متلخبط بيتحول لكود مترتب")


SCENES = {"patterns": patterns, "sql": sql, "refactoring": refactoring}
