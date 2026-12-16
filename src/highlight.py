"""Syntax colouring for PHP, Python and SQL snippets."""
import html, keyword, re
e = html.escape

PHP_KW = set("abstract array as break class clone const continue default echo else extends final fn float for foreach function if implements "
             "instanceof int interface match new null private protected public readonly return static string bool void true false throw use".split())
PY_KW = set(keyword.kwlist) | {"self", "print"}


def highlight(code, lang):
    comment = r"//[^\n]*" if lang == "php" else r"#[^\n]*"
    token = re.compile(rf"""(?P<s>f?"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*')|(?P<c>{comment})|(?P<v>\$\w+)|(?P<n>\b\d[\d_.]*\b)|(?P<w>\b[A-Za-z_]\w*\b)""")
    kw = PHP_KW if lang == "php" else PY_KW
    out, last = [], 0
    for m in token.finditer(code):
        out.append(e(code[last:m.start()], quote=False))
        kind, val = m.lastgroup, m.group()
        if kind == "w":
            kind = "k" if val in kw else ("t" if val[0].isupper() else "")
        text = e(val, quote=False)
        if kind == "c":
            text = f'<span class="c"><bdi>{text}</bdi></span>'
        elif kind:
            text = f'<span class="{kind}">{text}</span>'
        out.append(text)
        last = m.end()
    out.append(e(code[last:], quote=False))
    return "".join(out)



# ---------- SQL colouring ----------
KW = set("""add after all alter analyze and as asc before begin between by call case check column commit constraint create cross current
database declare default delete delimiter desc describe deterministic distinct drop duplicate each else end except exists explain
for foreign from full function grant group having identified if in index inner insert intersect interval into is join key left like
limit not null offset on or order outer over partition preceding prepare primary procedure recursive references returns return
revoke right rollback row rows select session set signal start table then to transaction trigger union unique update use user
using values view when where window with execute auto_increment true false unbounded following""".split())


def highlight_sql(code):
    token = re.compile(r"(?P<c>--[^\n]*)|(?P<s>'(?:''|\\.|[^'\\])*')|(?P<v>@\w+|\?)|(?P<n>\b\d[\d.]*\b)|(?P<w>\b[A-Za-z_]\w*\b)")
    out, last = [], 0
    for m in token.finditer(code):
        out.append(e(code[last:m.start()], quote=False))
        kind, val = m.lastgroup, m.group()
        if kind == "w":
            kind = "k" if val.lower() in KW else ("t" if code[m.end():m.end() + 1] == "(" else "")
        text = e(val, quote=False)
        if kind == "c":
            text = f'<span class="c">-- <bdi>{e(val[2:].strip(), quote=False)}</bdi></span>'
        elif kind:
            text = f'<span class="{kind}">{text}</span>'
        out.append(text)
        last = m.end()
    out.append(e(code[last:], quote=False))
    return "".join(out)

