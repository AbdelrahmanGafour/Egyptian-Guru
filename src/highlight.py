"""Syntax colouring for PHP, Python, JavaScript, TypeScript, Java, C#, C++ and SQL snippets."""
import html, keyword, re
e = html.escape

PHP_KW = set("abstract array as break class clone const continue default echo else extends final fn float for foreach function if implements "
             "instanceof int interface match new null private protected public readonly return static string bool void true false throw use".split())
PY_KW = set(keyword.kwlist) | {"self", "print"}
JS_KW = set("abstract as async await boolean break case catch class const constructor continue default else export extends false finally for "
            "from function get if implements import in instanceof interface let new null number of private protected public readonly return set static string "
            "super switch this throw true try type typeof undefined var void while yield any never unknown keyof".split())
CS_KW = set("abstract as async await bool break case catch char class const continue default do double else enum event false finally float for foreach "
            "if in int interface internal is lock long namespace new null object out override params private protected public readonly record ref return "
            "sealed static string struct switch this throw true try using var virtual void while yield get set init".split())
CPP_KW = set("auto bool break case catch char class const constexpr continue default delete do double else enum explicit false final float for if "
             "include inline int long namespace new noexcept nullptr operator override private protected public return short static struct switch template "
             "this throw true try typename using virtual void while std".split())
JAVA_KW = set("abstract boolean break case catch char class continue default double else enum extends false final finally float for if implements import "
              "instanceof int interface long new null package private protected public return short static super switch this throw throws true try var void "
              "while record sealed permits final override".split())


CONTROL = set("if else elif for foreach while do switch case break continue return throw try catch finally yield await import from export except raise with pass assert default using".split())


def highlight(code, lang):
    comment = r"#[^\n]*" if lang == "python" else r"//[^\n]*"
    string = r"""f?"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'"""
    if lang in ("js", "ts"):
        string += r"|`(?:\\.|[^`\\])*`"
    token = re.compile(rf"""(?P<s>{string})|(?P<c>{comment})|(?P<v>\$\w+)|(?P<n>\b\d[\d_.]*\b)|(?P<w>\b[A-Za-z_]\w*\b)""")
    kw = {"php": PHP_KW, "python": PY_KW, "js": JS_KW, "ts": JS_KW, "java": JAVA_KW, "cs": CS_KW, "cpp": CPP_KW}[lang]
    out, last = [], 0
    for m in token.finditer(code):
        out.append(e(code[last:m.start()], quote=False))
        kind, val = m.lastgroup, m.group()
        if kind == "w":
            kind = (("kc" if val in CONTROL else "k") if val in kw else ("t" if val[0].isupper() else ("f" if code[m.end():m.end() + 1] == "(" else "")))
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
            kind = ("kc" if val.lower() in CONTROL else "k") if val.lower() in KW else ("f" if code[m.end():m.end() + 1] == "(" else "")
        text = e(val, quote=False)
        if kind == "c":
            text = f'<span class="c">-- <bdi>{e(val[2:].strip(), quote=False)}</bdi></span>'
        elif kind:
            text = f'<span class="{kind}">{text}</span>'
        out.append(text)
        last = m.end()
    out.append(e(code[last:], quote=False))
    return "".join(out)

