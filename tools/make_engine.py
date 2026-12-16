"""Bundle sql.js (SQLite as WebAssembly) + the practice database + MySQL-style helper functions into one script."""
import base64, pathlib, re

ROOT = pathlib.Path(__file__).parent.parent
DIST = ROOT / "tools" / "node_modules" / "sql.js" / "dist"
js = (DIST / "sql-wasm.js").read_text()
b64 = base64.b64encode((DIST / "sql-wasm.wasm").read_bytes()).decode()

seed = (ROOT / "src" / "sql" / "practice.sql").read_text()
seed = re.sub(r"(?m)^(DROP DATABASE|CREATE DATABASE|USE) .*\n", "", seed)
seed = re.sub(r"INT PRIMARY KEY AUTO_INCREMENT", "INTEGER PRIMARY KEY", seed)
seed = seed.replace("AUTO_INCREMENT", "")
seed = re.sub(r"(?m)^--.*\n", "", seed)

engine = r'''
;(function () {
  var SEED = %s;
  var WASM = "%s";
  function bytes(b64) {
    var bin = atob(b64), out = new Uint8Array(bin.length);
    for (var i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
    return out;
  }
  function pad(n, w) { n = String(n); while (n.length < w) n = '0' + n; return n; }
  function toDate(v) { var d = new Date(String(v).slice(0, 10) + 'T00:00:00Z'); return isNaN(d) ? null : d; }
  var MON = ['January','February','March','April','May','June','July','August','September','October','November','December'];
  function fmt(v, f) {
    var d = toDate(v); if (!d || v === null) return null;
    return String(f).replace(/%%([YymdbMeH])/g, function (m, c) {
      switch (c) {
        case 'Y': return d.getUTCFullYear();
        case 'y': return pad(d.getUTCFullYear() %% 100, 2);
        case 'm': return pad(d.getUTCMonth() + 1, 2);
        case 'd': return pad(d.getUTCDate(), 2);
        case 'e': return d.getUTCDate();
        case 'b': return MON[d.getUTCMonth()].slice(0, 3);
        case 'M': return MON[d.getUTCMonth()];
        case 'H': return '00';
      }
    });
  }
  function install(db) {
    var f = function (name, n, fn) { db.create_function(name, fn); };
    f('CONCAT', -1, function () { for (var i = 0; i < arguments.length; i++) if (arguments[i] === null) return null; return [].join.call(arguments, ''); });
    f('CONCAT_WS', -1, function (sep) { var a = [].slice.call(arguments, 1).filter(function (x) { return x !== null; }); return a.join(sep); });
    f('CHAR_LENGTH', 1, function (s) { return s === null ? null : String(s).length; });
    f('CHARACTER_LENGTH', 1, function (s) { return s === null ? null : String(s).length; });
    f('IF', 3, function (c, a, b) { return c ? a : b; });
    f('DATEDIFF', 2, function (a, b) { var x = toDate(a), y = toDate(b); return x && y ? Math.round((x - y) / 86400000) : null; });
    f('YEAR', 1, function (v) { var d = toDate(v); return d ? d.getUTCFullYear() : null; });
    f('MONTH', 1, function (v) { var d = toDate(v); return d ? d.getUTCMonth() + 1 : null; });
    f('DAY', 1, function (v) { var d = toDate(v); return d ? d.getUTCDate() : null; });
    f('DAYOFMONTH', 1, function (v) { var d = toDate(v); return d ? d.getUTCDate() : null; });
    f('MONTHNAME', 1, function (v) { var d = toDate(v); return d ? MON[d.getUTCMonth()] : null; });
    f('DATE_FORMAT', 2, fmt);
    f('CEIL', 1, function (x) { return x === null ? null : Math.ceil(x); });
    f('CEILING', 1, function (x) { return x === null ? null : Math.ceil(x); });
    f('FLOOR', 1, function (x) { return x === null ? null : Math.floor(x); });
    f('POWER', 2, function (a, b) { return Math.pow(a, b); });
    f('POW', 2, function (a, b) { return Math.pow(a, b); });
    f('MOD', 2, function (a, b) { return b ? a %% b : null; });
    f('TRUNCATE', 2, function (x, d) { var m = Math.pow(10, d); return Math.trunc(x * m) / m; });
    f('LEFT', 2, function (s, n) { return s === null ? null : String(s).slice(0, n); });
    f('RIGHT', 2, function (s, n) { return s === null ? null : n <= 0 ? '' : String(s).slice(-n); });
    f('LOCATE', 2, function (sub, s) { return s === null ? null : String(s).indexOf(sub) + 1; });
    f('REVERSE', 1, function (s) { return s === null ? null : String(s).split('').reverse().join(''); });
    f('LPAD', 3, function (s, n, p) { s = String(s); while (s.length < n) s = p + s; return s.slice(0, n); });
    f('RPAD', 3, function (s, n, p) { s = String(s); while (s.length < n) s += p; return s.slice(0, n); });
    f('SUBSTRING', -1, function (s, a, b) { if (s === null) return null; s = String(s); a = a < 0 ? s.length + a : a - 1; return b === undefined ? s.slice(a) : s.slice(a, a + b); });
    f('CURDATE', 0, function () { return new Date().toISOString().slice(0, 10); });
    f('NOW', 0, function () { return new Date().toISOString().slice(0, 19).replace('T', ' '); });
    f('JSON_VALUE', 2, function (doc, path) {
      try {
        var v = JSON.parse(doc), parts = String(path).replace(/^\$\.?/, '').split(/\.|\[(\d+)\]/).filter(function (x) { return x !== undefined && x !== ''; });
        parts.forEach(function (p) { v = v === undefined || v === null ? v : v[p]; });
        return v === undefined || v === null ? null : (typeof v === 'object' ? JSON.stringify(v) : v);
      } catch (e) { return null; }
    });
  }
  window.makeSqlEngine = function () {
    return initSqlJs({ wasmBinary: bytes(WASM) }).then(function (SQL) {
      var db;
      function fresh() {
        if (db) db.close();
        db = new SQL.Database();
        install(db);
        db.exec('PRAGMA foreign_keys = ON;');
        db.exec(SEED);
      }
      fresh();
      return {
        reset: fresh,
        run: function (sql) {
          try {
            var res = db.exec(sql);
            return { results: res, changes: db.getRowsModified() };
          } catch (e) { return { error: String(e && e.message || e) }; }
        }
      };
    });
  };
})();
''' % (__import__("json").dumps(seed), b64)
(ROOT / "src" / "assets" / "sqlengine.js").write_text(js + "\n" + engine)
print(len(js), len(b64), len(seed))
