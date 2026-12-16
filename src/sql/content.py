"""Read the lesson files and split SQL scripts into statements."""
import pathlib, re

SRC = pathlib.Path(__file__).parent
LEVELS = ("beginner", "intermediate", "advanced")


def lessons():
    out = {}
    for fam in LEVELS:
        for block in re.split(r"(?m)^@ ", (SRC / "content" / f"{fam}.txt").read_text())[1:]:
            head, *parts = re.split(r"(?m)^## (\w+)\n", block)
            slug, en, ar, level = [x.strip() for x in head.split("|")]
            out[slug] = dict(slug=slug, en=en, ar=ar, family=fam, level=int(level),
                             **{k: v.strip().strip(";").strip() for k, v in zip(parts[::2], parts[1::2]) if k not in ("sql", "answer")},
                             **{k: v.strip() for k, v in zip(parts[::2], parts[1::2]) if k in ("sql", "answer")})
    return out


def statements(script):
    """(comments, sql, markers) for every statement, honouring DELIMITER lines."""
    delim, buf, comments, marks, out, show_delim = ";", [], [], set(), [], None
    for line in script.split("\n"):
        s = line.strip()
        mark = re.fullmatch(r"-- @(\w+)", s)
        if mark:
            marks.add(mark[1])
        elif s.startswith("DELIMITER "):
            delim = s.split()[1]
            show_delim = show_delim or s
        elif not buf and (s.startswith("--") or not s):
            if s:
                comments.append(s)
        else:
            buf.append(line)
            if s.endswith(delim):
                sql = "\n".join(buf)
                run = sql.rstrip()[: -len(delim)]
                shown = sql
                if delim != ";":
                    shown = f"DELIMITER {delim}\n{sql}\nDELIMITER ;"
                out.append(dict(comments=comments, sql=run, shown=shown, marks=marks))
                buf, comments, marks = [], [], set()
    if buf:
        raise ValueError("unterminated statement: " + "\n".join(buf))
    return out
