"""Run every example on a throw-away MariaDB server and save what really happens."""
import json, pathlib, shutil, subprocess, tempfile, time
import pymysql
from content import lessons, statements

SRC = pathlib.Path(__file__).parent
MODE = "ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ENGINE_SUBSTITUTION"
tmp = pathlib.Path(tempfile.mkdtemp(prefix="sqlrun-"))
sock = str(tmp / "db.sock")
subprocess.run(["mariadb-install-db", "--user=root", f"--datadir={tmp/'data'}", "--auth-root-authentication-method=normal"],
               check=True, capture_output=True)
server = subprocess.Popen(["mariadbd", "--user=root", f"--datadir={tmp/'data'}", f"--socket={sock}", "--skip-networking", f"--pid-file={tmp/'db.pid'}",
                           f"--sql-mode={MODE}", "--character-set-server=utf8mb4", f"--log-error={tmp/'err.log'}"])


def connect(user="root", password="", db=None):
    return pymysql.connect(unix_socket=sock, user=user, password=password, database=db, autocommit=True, charset="utf8mb4")


for _ in range(100):
    try:
        connect().close()
        break
    except pymysql.Error:
        time.sleep(0.2)


def text(v):
    return None if v is None else v.decode() if isinstance(v, bytes) else str(v)


def table(cur):
    return dict(cols=[d[0] for d in cur.description], rows=[[text(v) for v in r] for r in cur.fetchall()])


def fresh():
    """A new connection on a newly loaded practice database."""
    con = connect()
    cur = con.cursor()
    for user in ("report_user", "temp_user"):
        cur.execute(f"DROP USER IF EXISTS '{user}'@'localhost'")
    for st in statements((SRC / "practice.sql").read_text()):
        cur.execute(st["sql"])
    return con


def query(sql):
    cur = fresh().cursor()
    cur.execute(sql)
    return table(cur)


def run(script, where):
    con, others, results = fresh(), {}, []
    for st in statements(script):
        who = "B" if "B" in st["marks"] else "report" if "report" in st["marks"] else ""
        if who and who not in others:
            others[who] = connect(db="shop") if who == "B" else connect("report_user", "change-this-password", "shop")
        cur = (others[who] if who else con).cursor()
        res = dict(code="\n".join(st["comments"] + [st["shown"]]), who=who)
        try:
            cur.execute(st["sql"])
            if cur.description:
                res["table"] = table(cur)
            else:
                res["ok"] = cur.rowcount
            if "error" in st["marks"]:
                failures.append((where, "expected an error", st["sql"]))
        except pymysql.Error as ex:
            res["error"] = f"ERROR {ex.args[0]}: {ex.args[1]}"
            if "error" not in st["marks"]:
                failures.append((where, res["error"], st["sql"]))
        results.append(res)
    for c in [con, *others.values()]:
        c.close()
    return results


def picture(spec):
    out = dict(inputs=[])
    for line in spec.split("\n"):
        key, _, value = line.partition(":")
        value = value.strip()
        if key.startswith("in "):
            out["inputs"].append(dict(name=key[3:], sql=value, **query(value)))
        elif key == "out":
            out["out"] = query(value)
        elif key == "cols":
            out["cols"] = [c.strip() for c in value.split(",")]
        else:
            out[key] = value
    if "where" in out:
        first = out["inputs"][0]
        hit = query(f"SELECT * FROM ({first['sql']}) t WHERE {out['where']}")["rows"]
        first["hit"] = [i for i, r in enumerate(first["rows"]) if r in hit]
    return out


results, failures = {}, []
try:
    for slug, lesson in lessons().items():
        try:
            results[slug] = dict(sql=run(lesson["sql"], slug), answer=run(lesson["answer"], slug + " (exercise)"),
                                 pic=picture(lesson["pic"]))
        except Exception as ex:
            failures.append((slug, "crash", repr(ex)))
finally:
    server.terminate()
    server.wait(timeout=30)
    shutil.rmtree(tmp, ignore_errors=True)

(SRC / "results.json").write_text(json.dumps(results, ensure_ascii=False))
print(len(results), "lessons,", sum(len(r["sql"]) + len(r["answer"]) for r in results.values()), "statements,", len(failures), "failures")
for f in failures:
    print(*f, sep=" | ")
