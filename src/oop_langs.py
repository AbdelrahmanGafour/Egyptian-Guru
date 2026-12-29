"""One language at a time: turns the OOP course's shared text and recorded traces into the learner's language.

* `resolve(text, lang)`   `[[python: text | java,cs: text | *: text]]` keeps only the part for that language.
* `Lesson(codes)`         rewrites names in text (`car2.speed` -> `$car2->speed`, `car2.Speed`) using names that
                          really appear in that language's code of the lesson.
* `translate(...)`        moves a trace recorded on the Python version onto the same program in another language.
                          Returns None when any step has no sure counterpart: no player is better than a wrong one.
"""
import re

ALL = ("php", "python", "js", "ts", "java", "cs", "cpp")
NAMES = {"php": "PHP", "python": "Python", "js": "JavaScript", "ts": "TypeScript", "java": "Java", "cs": "C#", "cpp": "C++"}
CHOICE = re.compile(r"\[\[(.+?)\]\]", re.S)


def resolve(text, lang):
    def one(m):
        rest = None
        for part in re.split(r"\s*\|\s*(?=[\w,*]+:)", m[1]):
            who, _, body = part.partition(":")
            if lang in [w.strip() for w in who.split(",")]:
                return body.strip()
            if who.strip() == "*":
                rest = body.strip()
        return rest or ""
    return re.sub(r"[ ]{2,}", " ", CHOICE.sub(one, text)).strip()


def norm(name):
    return re.sub(r"[_#$]", "", name).lower()


def strip_noise(line, lang):
    """The line without comments; strings stay (they help matching)."""
    out, quote, i = "", None, 0
    while i < len(line):
        ch = line[i]
        if quote:
            out += ch
            if ch == "\\":
                out += line[i + 1:i + 2]; i += 1
            elif ch == quote:
                quote = None
        elif ch in "\"'`":
            quote = ch; out += ch
        elif (lang == "python" and ch == "#") or (lang != "python" and line.startswith("//", i)):
            break
        else:
            out += ch
        i += 1
    return out


SAME = {"echo": "print", "println": "print", "log": "print", "writeline": "print", "cout": "print", "raise": "throw", "except": "catch",
        "elif": "if", "foreach": "for", "none": "null", "nullptr": "null", "len": "size", "count": "size", "length": "size", "append": "add", "push": "add",
        "pushback": "add", "emplaceback": "add"}
NOISE = set("""self this new const let var auto std string int double float bool boolean void public private protected static final function def number
 str any system out console phpeol endl list arraylist override virtual readonly vector array map unique ptr make shared move f s in of as tostring cs str
 and or not is println object using namespace import get set""".split())


def tokens(line, lang):
    words = re.findall(r"[A-Za-z_#$][\w]*|\d+", strip_noise(line, lang))
    out = []
    for w in words:
        n = norm(w)
        n = SAME.get(n, n)
        if n and n not in NOISE:
            out.append(n)
    if lang == "php" and re.match(r"\s*(\$\w+)?\[\] =|.*\[\] = ", line):
        out.append("add")
    return out


def alike(a, b):
    if not a or not b:
        return 0
    a, b = list(a), list(b)
    both = 0
    rest = b[:]
    for t in a:
        if t in rest:
            rest.remove(t); both += 1
    return 2 * both / (len(a) + len(b))


CTOR = "·ctor"
SPECIAL = {"__eq__": ("equals", "operator=="), "__str__": ("tostring", "str"), "__len__": ("size", "count", "length"), "__repr__": ("tostring",),
           "__add__": ("plus", "add", "operator+"), "__iter__": ("getiterator", "iterator"), "__hash__": ("hashcode", "gethashcode")}


def scopes(code, lang):
    """{(class, function): [line numbers]} with '' for the main program, by counting braces."""
    found, classes, stack, depth, pending = {}, {}, [], 0, None
    for no, raw in enumerate(code.split("\n"), 1):
        line = re.sub(r"\"(\\.|[^\"\\])*\"|'(\\.|[^'\\])*'|`(\\.|[^`\\])*`", '""', strip_noise(raw, lang))
        cls = next((s[1] for s in reversed(stack) if s[0] == "class"), None)
        fn = next((s[1] for s in reversed(stack) if s[0] == "fn"), None)
        if m := re.search(r"\b(?:class|interface|trait|struct|enum(?: class)?|record)\s+(\w+)", line):
            if not fn or lang not in ("java", "cs", "cpp"):
                pending = ("class", m[1], depth)
                cls = m[1]
        elif fn is None or (cls and stack[-1][0] == "class"):
            m = re.search(r"([~#\w]+|operator\S+?)\s*\(", re.sub(r"^\s*(?:@\w+\s+)+", "", line))
            if lang == "cs" and cls and (prop := re.match(r"\s*public (?!class|interface|enum)[\w<>\[\]]+ (\w+)\s*$", line)):
                pending = ("fn", prop[1], depth)  # a property: its get and set live in one block
                fn = prop[1]
            is_def = fn is None and m and not re.match(r"\s*(?:if|for|foreach|while|switch|return|throw|catch|echo|new|super|console|std::(?:cout|cerr|move|sort))\b", line) and (
                (cls and not re.match(r"\s*[\w.$>-]+\(.*\);\s*$", line)) or re.search(r"\b(function|main|Main)\b", line)
                or (lang == "cpp" and re.match(r"\s*(?:template.*)?[\w:<>&*\s]+\s[&*]?\w+\([^;]*\)\s*(?:const\s*)?\{", line)))
            if is_def and not (lang in ("php", "js", "ts") and not cls and "function" not in line):
                name = m[1]
                if name in ("__construct", "constructor") or (cls and name == cls):
                    name = CTOR
                pending = ("fn", "" if name in ("main", "Main") else name, depth)
                fn = pending[1]
        if pending and pending[0] == "fn" or fn is not None:
            here = pending[1] if pending and pending[0] == "fn" else fn
            owner = "" if here == "" else (cls or "")
            found.setdefault((norm(owner), here if here == CTOR else norm(here)), []).append(no)
        elif cls or pending:
            classes.setdefault(norm(cls or pending[1]), []).append(no)
        elif lang in ("php", "js", "ts") and line.strip():
            found.setdefault(("", ""), []).append(no)
        for ch in line:
            if ch == "{":
                stack.append(pending if pending else ("block", "", depth)); pending = None; depth += 1
            elif ch == "}":
                depth -= 1
                if stack:
                    stack.pop()
        if pending and line.rstrip().endswith(";"):
            pending = None  # a declaration without a body
    return found, classes


def align(py, other, code_py, code, lang):
    """Monotone best matching of Python lines onto the other language's lines: {python line: (line, score)}."""
    A = [tokens(code_py[n - 1], "python") for n in py]
    B = [tokens(code[n - 1], lang) for n in other]
    W = [[alike(a, b) for b in B] for a in A]
    best = [[0.0] * (len(B) + 1) for _ in range(len(A) + 1)]
    for i in range(len(A) - 1, -1, -1):
        for j in range(len(B) - 1, -1, -1):
            # several Python lines may share one line of the other language (one-line bodies)
            best[i][j] = max(best[i][j + 1], best[i + 1][j], W[i][j] - 0.2 + max(best[i + 1][j + 1], best[i + 1][j]) if W[i][j] >= 0.3 else 0)
    out, i, j = {}, 0, 0
    while i < len(A) and j < len(B):
        if W[i][j] >= 0.3 and abs(best[i][j] - (W[i][j] - 0.2 + max(best[i + 1][j + 1], best[i + 1][j]))) < 1e-9:
            out[py[i]] = (other[j], W[i][j])
            j += best[i + 1][j + 1] >= best[i + 1][j]
            i += 1
        elif abs(best[i][j] - best[i][j + 1]) < 1e-9:
            j += 1
        else:
            i += 1
    return out


class Names:
    """Python identifiers -> the same identifiers as written in the other language."""
    def __init__(self, codes, lang):
        self.lang, self.text = lang, "\n".join(codes)
        self.ids = {}
        clean = "\n".join(strip_noise(x, lang) for x in self.text.split("\n"))
        for w in re.findall(r"[$#]?[A-Za-z_]\w*", clean):
            self.ids.setdefault(norm(w), []).append(w)

    def get(self, name, kind=""):
        have = self.ids.get(norm(name))
        if not have:
            return None
        have = list(dict.fromkeys(have))
        if self.lang == "php":
            dollar = [w for w in have if w.startswith("$")]
            if kind == "var":
                return dollar[0] if dollar else None
            have = [w.lstrip("$") for w in have]
        elif kind == "var":  # a local name: prefer the lower-case spelling
            have = sorted(have, key=lambda w: (w[0].isupper() != name[0].isupper(), w.startswith("_")))
        elif kind == "attr" and self.lang == "cs":
            fields = [w for w in have if re.search(rf"(?:public|private|protected|readonly)[^;(){{}}\n]*\b{w}\b\s*(?:;|=|\{{|,)", self.text)]
            have = fields or sorted(have, key=lambda w: not w[0].isupper())
        if name in have and not (kind == "attr" and self.lang == "cs"):
            return name
        return have[0]


class Words:
    """Rewrites the `code` parts of the shared Arabic text the way one language writes them, only when the result
    really appears in that language's code of the lesson."""
    def __init__(self, codes, lang):
        self.lang, self.code, self.names = lang, "\n".join(codes), Names(codes, lang)

    def text(self, raw):
        return re.sub(r"`([^`]+)`", lambda m: "`" + self.word(m[1]) + "`", resolve(raw, self.lang))

    def member(self, name, call):
        """`name` as this language writes it: a function when it is called, else a field."""
        ids = [w.lstrip("$") for w in self.names.ids.get(norm(name), [])]
        for w in [name] + ids:
            if bool(re.search(rf"(?<![\w$]){re.escape(w)}\s*\(", self.code)) == call and w in ids:
                return w
        if not call and ids:
            return self.names.get(name, "attr")
        return None

    def word(self, c):
        c = self.rewrite(c)
        if self.lang == "cs":  # every call of a chain, not only the first
            c = re.sub(r"(?<=\.)(\w+)(?=\()", lambda m: self.member(m[1], True) or m[1], c)
        return c

    def rewrite(self, c):
        lang = self.lang
        me = {"python": "self", "php": "$this"}.get(lang, "this")
        if c in ("this", "self", "$this"):
            return me
        if m := re.fullmatch(r"(?:this|self)\.(\w+)(?:( \+?= )(\w+))?", c):
            left = me + ("->" if lang in ("php", "cpp") else ".") + (self.member(m[1], False) or m[1])
            return left + (f"{m[2]}{'$' if lang == 'php' and not m[3].isdigit() else ''}{m[3]}" if m[2] else "")
        if m := re.fullmatch(r"(?:this|self)\.(\w+)(\(.*\))", c):
            return me + ("->" if lang in ("php", "cpp") else ".") + (self.member(m[1], True) or m[1]) + m[2]
        if m := re.fullmatch(r"(?:this|self)\.(\w+)\.(\w+)(\(.*\))", c):
            left, name = self.rewrite("this." + m[1]), self.member(m[2], True) or m[2]
            return left + ("->" if left + "->" + name in self.code else ".") + name + m[3]
        if m := re.fullmatch(r"new (\w+)(\(.*)", c):
            return m[1] + m[2] if lang in ("python", "cpp") else c
        if c in ("return this", "return self"):
            return "return " + ("*this" if lang == "cpp" else me)
        if lang == "cs" and re.search(rf"\binterface I{re.escape(c)}\b", self.code):
            return "I" + c
        if re.fullmatch(r"[A-Za-z_]\w+", c) and not re.search(rf"\b{c}\b", self.code):
            return (self.names.get(c, "attr") or c).lstrip("$#")
        if m := re.fullmatch(r"(\w+)(\(.*\))", c):
            return (self.member(m[1], True) or m[1]) + m[2]
        if m := re.fullmatch(r"([A-Za-z]\w*)\.([A-Za-z]\w*)(\(.*\))?((?: = .+)?)", c):
            who, what, args, rest = m[1], m[2], m[3] or "", m[4]
            name = self.member(what, bool(args))
            if not name:
                return c
            if who[0].isupper():
                owner = self.names.get(who)
                if not owner:
                    return c
                for sep in ("::$", "::", "."):
                    if (sep != "::$" or lang == "php") and re.search(re.escape(owner + sep + name) + r"\b", self.code):
                        return owner + sep + name + args + rest
                sep = "::" if lang in ("php", "cpp") else "."
                return owner + sep + name + args + rest
            owner = self.names.get(who, "var") or (("$" + who) if lang == "php" else who)
            return owner + ("->" if lang == "php" else ".") + name + args + rest
        return c


class Miss(Exception):
    pass


def translate(trace, code_py, code, lang):
    if lang == "python":
        return trace
    try:
        return _translate(trace, code_py, code, lang)
    except Miss as ex:
        translate.why = str(ex)
        return None


translate.why = ""


def _translate(trace, code_py, code, lang):
    L_py, L = code_py.rstrip("\n").split("\n"), code.rstrip("\n").split("\n")
    found, classes = scopes(code, lang)
    names = Names([code], lang)

    def scope_of(fn):
        if not fn:
            return found.get(("", "")), None
        cls, _, f = fn.rpartition(".")
        cls = norm(cls.split(".")[-1])
        want = [CTOR] if f == "__init__" else list(SPECIAL.get(f, ())) + [norm(f)]
        for f2 in want:
            if (cls, f2) in found:
                return found[(cls, f2)], cls
        pair = [found[k] for k in ((cls, "get" + norm(f)), (cls, "set" + norm(f))) if k in found]
        if pair:  # a Python property has one name for both
            return sorted(sum(pair, [])), cls
        if not cls and any(k[1] == norm(f) for k in found):
            return next(v for k, v in found.items() if k[1] == norm(f)), None
        return None, cls

    where = {}
    for fn in {s["f"] for s in trace["steps"]}:
        lines = sorted({s["l"] for s in trace["steps"] if s["f"] == fn})
        target, cls = scope_of(fn)
        got = align(lines, target, L_py, L, lang) if target else {}
        for n in lines:
            if n in got:
                where[(fn, n)] = got[n][0]
                continue
            if fn.endswith("__init__"):  # promoted parameters, initializer lists and field defaults live outside a body
                m = re.match(r"\s*self\.(\w+)", L_py[n - 1])
                fields = [k for k in classes.get(cls, []) if m and norm(m[1]) in map(norm, re.findall(r"[#$]?\w+", strip_noise(L[k - 1], lang)))]
                pick = target[0] if target and (len(target) == 1 or not fields or (lang in ("php", "cpp") and m and norm(m[1]) in map(norm, re.findall(r"\w+", L[target[0] - 1])))) else fields[0] if fields else None
                if pick:
                    where[(fn, n)] = pick
                    continue
            elif target and len([t for t in target if L[t - 1].strip() not in "{}"]) == 1:
                where[(fn, n)] = target[0]
                continue
            raise Miss(f"line {n} in {fn or 'main'}: {L_py[n - 1].strip()}")

    thrown = re.findall(r"throw\s+(?:new\s+)?((?:std::|\\)?\w+)", code)
    own = set(re.findall(r"class\s+(\w+)", code_py))

    def var(name):
        if name == "self":
            return {"php": "$this"}.get(lang, "this")
        got = names.get(name, "var")
        if not got:
            raise Miss(f"name {name}")
        return got

    def attr(name):
        got = names.get(name, "attr")
        if not got:
            raise Miss(f"attribute {name}")
        return got

    def klass(name):
        got = names.get(name)
        if not got:
            raise Miss(f"class {name}")
        return got

    def func(fn):
        cls, _, f = fn.rpartition(".")
        cls = cls.split(".")[-1]
        if f == "__init__":
            c = klass(cls)
            return {"php": c + "::__construct", "js": c + ".constructor", "ts": c + ".constructor"}.get(lang, c)
        for f2 in list(SPECIAL.get(f, ())) + [f, "get" + f, "set" + f]:
            got = names.get(f2)
            if got:
                return (klass(cls) + ("::" if lang in ("php", "cpp") else ".") if cls else "") + got
        raise Miss(f"function {fn}")

    def value(v):
        def word(m):
            w = m[0]
            if w[0] in "'\"":
                body = w[1:-1]
                return '"' + body.replace("\\'", "'").replace('"', '\\"') + '"'
            if w in ("True", "False"):
                return w.lower()
            if w == "None":
                return {"cpp": "nullptr"}.get(lang, "null")
            if re.fullmatch(r"\w*(Error|Exception)", w) and w not in own:
                if len(set(thrown)) == 1:
                    return thrown[0]
                raise Miss(f"exception {w}")
            if w in own:
                return klass(w)
            return names.get(w) or w
        return re.sub(r"'(?:\\.|[^'\\])*'|\"(?:\\.|[^\"\\])*\"|[A-Za-z_]\w*", word, v)

    def piece(m):  # one `code` part of a sentence, tagged by its kind
        kind, body = m[1], m[2]
        if kind == "v":
            return "`" + var(body) + "`"
        if kind == "a":
            return "`" + attr(body) + "`"
        if kind == "o":  # an object: a variable name or `Class #n`
            return "`" + (value(body) if "#" in body else var(body)) + "`"
        if kind == "p":  # owner.attribute
            who, _, a = body.rpartition(".")
            left = value(who) if "#" in who else var(who)
            return "`" + left + ("->" if lang == "php" else ".") + attr(a) + "`"
        if kind == "s":  # Class.attribute, shared
            c, _, a = body.rpartition(".")
            sep = {"php": "::$", "cpp": "::"}.get(lang, ".")
            return "`" + klass(c) + sep + attr(a) + "`"
        if kind == "f":
            return "`" + func(body) + "()`"
        if kind == "x":
            return "`" + value(body) + "`"
        return "`" + body + "`"  # printed text

    steps, shown = [], 0
    for s in trace["steps"]:
        if s["n"] > shown and "print" in tokens(L_py[s["l"] - 1], "python") and "print" not in tokens(L[where[(s["f"], s["l"])] - 1], lang):
            raise Miss(f"line {s['l']} prints, its counterpart does not")
        shown = s["n"]
        st = dict(l=where[(s["f"], s["l"])], f=func(s["f"]) if s["f"] else "", n=s["n"],
                  say=[re.sub(r"`(\w)¦(.*?)`", piece, t) for t in s["say"]],
                  m={var(k): value(v) for k, v in s["m"].items()},
                  v={var(k): value(v) for k, v in s["v"].items()},
                  o={value(k): {attr(a): value(v) for a, v in (d or {}).items()} for k, d in s["o"].items()},
                  c={klass(k): {attr(a): value(v) for a, v in d.items()} for k, d in s["c"].items()})
        if lang == "cpp":  # a C++ variable is the object, it does not point at it
            st["say"] = [t.replace(" بيشاور على ", " هو ") for t in st["say"]]
        if steps and steps[-1] == st:
            continue
        steps.append(st)
    return dict(steps=steps, out=trace["out"])


def plain(trace):
    """The Python trace itself, without the kind tags."""
    return dict(out=trace["out"], steps=[dict(s, say=[re.sub(r"`(\w)¦(.*?)`", lambda m: "`" + m[2] + ("()" if m[1] == "f" else "") + "`", t) for t in s["say"]])
                                        for s in trace["steps"]])
