"""Run every Python example of the OOP course line by line and record what happened to its objects.

    python src/oop/make_traces.py      # writes src/oop/traces.json

Each step holds the line that ran, the variables and objects after it, the output so far, and a
sentence in Egyptian Arabic built from the difference with the step before it.
"""
import ast, builtins, enum, inspect, io, json, pathlib, re, sys

HERE = pathlib.Path(__file__).parent
MAX_STEPS = 80
FILE = "<lesson>"


def short(s, n=44):
    return s if len(s) <= n else s[:n - 1] + "…"


class Tracer:
    def __init__(self, code):
        self.code, self.events, self.keep, self.nums = code, [], [], {}
        self.per_class = {}
        self.out = io.StringIO()
        tree = ast.parse(code)
        self.skip = set()  # definitions and imports: nothing to watch there
        for node in tree.body:
            if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.Import, ast.ImportFrom)):
                self.skip.update(range(min([node.lineno] + [d.lineno for d in getattr(node, "decorator_list", [])]), node.lineno + 1))
            if isinstance(node, ast.Assign) and "TypeVar(" in ast.unparse(node):
                self.skip.add(node.lineno)
        self.classes = {n.name for n in ast.walk(tree) if isinstance(n, ast.ClassDef)}
        self.env = {"__name__": "__main__", "__builtins__": builtins}

    # ---------- values ----------
    def mine(self, v):
        return (type(v).__module__ == "__main__" and type(v).__name__ in self.classes
                and not isinstance(v, (enum.Enum, BaseException, type)))

    def ref(self, v):
        if id(v) not in self.nums:
            name = type(v).__name__
            self.per_class[name] = self.per_class.get(name, 0) + 1
            self.nums[id(v)] = f"{name} #{self.per_class[name]}"
            self.keep.append(v)
        return self.nums[id(v)]

    def show(self, v, found, depth=0):
        if self.mine(v):
            r = self.ref(v)
            if r not in found:
                found[r] = None
                attrs = dict(getattr(v, "__dict__", {}))
                for k in type(v).__mro__:
                    slots = k.__dict__.get("__slots__", ())
                    for s in (slots,) if isinstance(slots, str) else slots:
                        try:
                            attrs[s] = object.__getattribute__(v, s)
                        except AttributeError:
                            pass
                found[r] = {self.plain(k): self.show(x, found, depth + 1) for k, x in attrs.items()}
            return "→ " + r
        if isinstance(v, enum.Enum):
            return f"{type(v).__name__}.{v.name}"
        if isinstance(v, BaseException):
            return short(f"{type(v).__name__}: {v.args[0] if v.args else ''}")
        if isinstance(v, type):
            return v.__name__
        if depth < 4 and type(v) in (list, tuple, set, frozenset):
            a, b = {list: "[]", tuple: "()"}.get(type(v), "{}")
            return a + ", ".join(self.show(x, found, depth + 1) for x in v) + b
        if depth < 4 and type(v) is dict:
            return "{" + ", ".join(f"{self.show(k, found, depth + 1)}: {self.show(x, found, depth + 1)}" for k, x in v.items()) + "}"
        if isinstance(v, (str, int, float, bool, type(None))):
            return short(repr(v))
        if callable(v):
            return getattr(v, "__name__", "function") + "()"
        return type(v).__name__

    def plain(self, k):
        for c in self.classes:
            if k.startswith(f"_{c.lstrip('_')}__"):
                return k[len(c.lstrip("_")) + 1:]
        return k

    def shown(self, name, v):
        return not (name == "_" or name.startswith("__") or name.startswith(".") or isinstance(v, type) or inspect.ismodule(v)
                    or inspect.isfunction(v) and v.__name__ == name or type(v).__module__ == "typing" or name == "annotations"
                    or inspect.isbuiltin(v))

    def snap(self, frame):
        found, main = {}, {}
        for k, v in list(self.env.items()):
            if self.shown(k, v):
                main[k] = self.show(v, found)
        local = {}
        if frame.f_code.co_name != "<module>":
            for k, v in list(frame.f_locals.items()):
                if k != "__class__" and self.shown(k, v):
                    local[k] = self.show(v, found)
        static = {}
        for c in list(self.env.values()):
            if isinstance(c, type) and c.__module__ == "__main__" and not issubclass(c, enum.Enum):
                data = {self.plain(k): self.show(v, found) for k, v in vars(c).items()
                        if not (k.startswith("__") and k.endswith("__")) and not k.startswith("_abc") and k not in vars(c).get("__slots__", ())
                        and not callable(v) and not isinstance(v, (property, staticmethod, classmethod))
                        and type(v).__name__ not in ("member_descriptor", "getset_descriptor", "cached_property")
                        and k not in getattr(c, "__dataclass_fields__", {})}
                if data:
                    static[c.__name__] = data
        return dict(main=main, local=local, objects=found, static=static, out=len(self.out.getvalue()))

    # ---------- running ----------
    def name(self, frame):
        n = re.sub(r"\.<(?!module)\w+>$", "", frame.f_code.co_qualname.replace("<locals>.", ""))
        return "" if n == "<module>" else n

    def hook(self, frame, event, arg):
        if frame.f_code.co_filename != FILE:
            return None
        if frame.f_code.co_name != "<module>" and not frame.f_code.co_flags & inspect.CO_OPTIMIZED:
            return None  # a class body
        if frame.f_code.co_name.startswith("<") and frame.f_code.co_name != "<module>":
            return None  # lambdas and generator expressions
        if frame.f_code.co_name == "__annotate__":
            return None
        caller = frame.f_back.f_lineno if frame.f_back and frame.f_back.f_code.co_filename == FILE else None
        extra = {}
        if event == "return":
            extra = dict(value=None if arg is None else self.show(arg, {}))
        if event == "exception":
            extra = dict(error=arg[0].__name__)
        self.events.append(dict(kind=event, line=frame.f_lineno, fn=self.name(frame), caller=caller, caller_fn=self.name(frame.f_back) if caller else "", s=self.snap(frame), **extra))
        return self.hook

    def run(self):
        old, sys.stdout = sys.stdout, self.out
        main = sys.modules["__main__"]
        failed = None
        try:
            program = compile(self.code, FILE, "exec")
            sys.settrace(self.hook)
            try:
                exec(program, self.env)
            finally:
                sys.settrace(None)
        except Exception as ex:
            failed = f"{type(ex).__name__}: {ex}"
        finally:
            sys.stdout = old
            sys.modules["__main__"] = main
        return failed

    # ---------- steps ----------
    def steps(self):
        ev, out = self.events, []
        for i, e in enumerate(ev):
            after = ev[i + 1]["s"] if i + 1 < len(ev) else e["s"]
            nxt = ev[i + 1] if i + 1 < len(ev) else None
            if e["kind"] == "line":
                if not e["fn"] and e["line"] in self.skip:
                    continue
                step = dict(line=e["line"], fn=e["fn"], s=after)
                if nxt and nxt["kind"] == "call":
                    step["call"] = nxt["fn"]
                if nxt and nxt["kind"] == "exception":
                    step["error"] = nxt["error"]
                if nxt and nxt["kind"] == "return" and nxt["value"] is not None:
                    step["value"] = nxt["value"]
                out.append(step)
            elif e["kind"] == "return" and e["fn"] and nxt and nxt["kind"] != "exception":
                # back in the caller: worth a step only when that line then changed something
                step = dict(line=e["caller"], fn=e["caller_fn"], s=after, back=e["fn"])
                if nxt["kind"] == "call":
                    step["call"] = nxt["fn"]
                before = {k: v for k, v in out[-1]["s"].items() if k != "local"} if out else None
                if e["caller"] and ({k: v for k, v in after.items() if k != "local"} != before or "call" in step):
                    out.append(step)
        return out


def owner(ref, s):
    """The name a learner would use for an object: the variable that points at it."""
    for scope in (s["main"], s["local"]):
        for k, v in scope.items():
            if v == "→ " + ref and k != "self":
                return k
    return None


def describe(prev, step, printed):
    """Sentences about the step. Each `code` part starts with its kind (v variable, a attribute, o object, p owner.attribute,
    s shared attribute, f function, x value, t printed text) so oop_langs.py can write it in another language."""
    s, say = step["s"], []

    def points(k, v):
        return f"`v¦{k}` بيشاور على `o¦{v[2:]}`" if v.startswith("→ ") else f"`v¦{k}` بقى `x¦{v}`"

    for r in s["objects"]:
        if r not in prev["objects"]:
            say.append(f"اتعمل object جديد: `o¦{r}`")
    for r, attrs in s["objects"].items():
        old = prev["objects"].get(r, {}) or {}
        who = owner(r, s) or r
        for k, v in (attrs or {}).items():
            if k not in old:
                say.append(f"`a¦{k}` اتخزّنت جوه `o¦{who}` بقيمة `x¦{v}`")
            elif old[k] != v:
                say.append(f"`p¦{who}.{k}` اتغيّرت من `x¦{old[k]}` لـ `x¦{v}`")
    for c, data in s["static"].items():
        for k, v in data.items():
            old = prev["static"].get(c, {}).get(k)
            if old is not None and old != v:
                say.append(f"`s¦{c}.{k}` المشتركة اتغيّرت من `x¦{old}` لـ `x¦{v}`")
    for k, v in s["main"].items():
        if prev["main"].get(k) != v:
            say.append(points(k, v))
    if not step.get("call") and step.get("fn") == prev.get("fn"):
        for k, v in s["local"].items():
            if k != "self" and prev["local"].get(k) != v and k not in s["main"]:
                say.append(points(k, v))
    if printed:
        say.append("اتطبع على الشاشة: " + " ، ".join(f"`t¦{short(x, 60)}`" for x in printed.rstrip("\n").split("\n")))
    if step.get("error"):
        say.append(f"حصل exception من نوع `x¦{step['error']}`")
    if step.get("value") is not None and step.get("fn"):
        say.append(f"`f¦{step['fn']}` بترجّع `x¦{step['value']}`")
    if step.get("call"):
        say.append(f"دخلنا `f¦{step['call']}`")
    return say[:4]


def trace(code):
    t = Tracer(code)
    failed = t.run()
    text, prev, steps = t.out.getvalue(), dict(main={}, local={}, objects={}, static={}, out=0, fn=""), []
    for st in t.steps():
        s = st["s"]
        say = describe(prev, st, text[prev["out"]:s["out"]])
        if not say and "back" in st:
            continue  # returned to the caller and nothing changed
        steps.append(dict(l=st["line"], f=st["fn"], say=say or ["السطر ده اتنفّذ، ومفيش حاجة اتغيّرت في البيانات"],
                          m=s["main"], v=s["local"], o=s["objects"], c=s["static"], n=s["out"]))
        prev = dict(s, fn=st["fn"])
    return dict(steps=steps, out=text), failed


def main():
    ex = json.loads((HERE / "examples.json").read_text(encoding="utf-8"))
    result, bad = {}, 0
    for key, langs in ex["code"].items():
        if "~" in key or key.endswith("#0") or "python" not in langs:
            continue
        data, failed = trace(langs["python"])
        if failed or data["out"].strip() != ex["out"][key]["python"].strip():
            print("FAIL", key, failed or "output differs from examples.json"); bad += 1
            continue
        if not data["steps"] or len(data["steps"]) > MAX_STEPS:
            print("SKIP", key, len(data["steps"]), "steps")
            continue
        result[key] = data
    (HERE / "traces.json").write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    counts = sorted(len(d["steps"]) for d in result.values())
    print(len(result), "traces, steps min/median/max:", counts[0], counts[len(counts) // 2], counts[-1], "| failed:", bad)
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
