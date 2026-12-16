/* VS Code-style syntax colouring for the code editors (a port of highlight.py).
   kodHL.html(code, lang) -> HTML string;  kodHL.attach(textarea, getLang) -> live colouring behind a textarea. */
(function () {
  function set(s) { var o = {}; s.split(' ').forEach(function (w) { o[w] = 1; }); return o; }
  var PY = 'False None True and as assert async await break class continue def del elif else except finally for from global if import in is lambda nonlocal not or pass raise return try while with yield self print';
  var KW = {
    php: set('abstract array as break class clone const continue default echo else extends final fn float for foreach function if implements instanceof int interface match new null private protected public readonly return static string bool void true false throw use try catch finally enum'),
    python: set(PY),
    js: set('abstract as async await boolean break case catch class const constructor continue default else export extends false finally for from function get if implements import in instanceof interface let new null number of private protected public readonly return set static string super switch this throw true try type typeof undefined var void while yield any never unknown keyof'),
    cs: set('abstract as async await bool break case catch char class const continue default do double else enum event false finally float for foreach if in int interface internal is lock long namespace new null object out override params private protected public readonly record ref return sealed static string struct switch this throw true try using var virtual void while yield get set init'),
    cpp: set('auto bool break case catch char class const constexpr continue default delete do double else enum explicit false final float for if include inline int long namespace new noexcept nullptr operator override private protected public return short static struct switch template this throw true try typename using virtual void while std'),
    java: set('abstract boolean break case catch char class continue default double else enum extends false final finally float for if implements import instanceof int interface long new null package private protected public return short static super switch this throw throws true try var void while record sealed permits override'),
    sql: set('add after all alter and as asc before begin between by call case check column commit constraint create cross current database declare default delete delimiter desc describe distinct drop duplicate each else end except exists explain for foreign from full function grant group having if in index inner insert intersect interval into is join key left like limit not null offset on or order outer over partition primary procedure recursive references returns return revoke right rollback row rows select set start table then to transaction trigger union unique update use user using values view when where window with true false')
  };
  KW.ts = KW.js;
  var CONTROL = set('if else elif for foreach while do switch case break continue return throw try catch finally yield await import from export except raise with pass assert default using');
  var STR = '"(?:\\\\.|[^"\\\\\\n])*"|\'(?:\\\\.|[^\'\\\\\\n])*\'';
  function re(lang) {
    var str = lang === 'js' || lang === 'ts' ? STR + '|`(?:\\\\.|[^`\\\\])*`' : STR;
    if (lang === 'sql') return /(--[^\n]*)|('(?:''|\\.|[^'\\])*')|(@\w+|\?)|(\b\d[\d.]*\b)|(\b[A-Za-z_]\w*\b)/g;
    var cm = lang === 'python' ? '#[^\\n]*' : '\\/\\/[^\\n]*|\\/\\*[\\s\\S]*?\\*\\/';
    var pre = lang === 'cpp' ? '|^[ \\t]*#\\w+' : lang === 'php' ? '|<\\?php|\\?>' : '';
    return new RegExp('(' + cm + ')|(' + str + ')|(\\$\\w+)|(\\b\\d[\\d_.]*\\b)|(\\b[A-Za-z_]\\w*\\b)' + (pre ? '|(' + pre.slice(1) + ')' : ''), 'gm');
  }
  function esc(s) { return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }
  function html(code, lang) {
    var kw = KW[lang] || {}, rx = re(lang), out = '', last = 0, m;
    while ((m = rx.exec(code))) {
      out += esc(code.slice(last, m.index));
      var v = m[0], cls = '';
      if (m[1]) cls = 'c';
      else if (m[2]) cls = 's';
      else if (m[3]) cls = lang === 'sql' ? 'v' : 'v';
      else if (m[4]) cls = 'n';
      else if (m[5]) {
        var low = lang === 'sql' ? v.toLowerCase() : v;
        if (kw[low]) cls = CONTROL[low] ? 'kc' : 'k';
        else if (/^[A-Z]/.test(v) && lang !== 'sql') cls = 't';
        else if (code.charAt(rx.lastIndex) === '(') cls = 'f';
      } else if (m[6]) cls = 'kc';
      out += cls ? '<span class="' + cls + '">' + esc(v) + '</span>' : esc(v);
      last = rx.lastIndex;
    }
    return out + esc(code.slice(last));
  }
  /* The textarea stays the real editor; a coloured <pre> sits behind it and is kept in step. */
  function attach(ta, getLang) {
    var wrap = document.createElement('div'), pre = document.createElement('pre'), cs = getComputedStyle(ta);
    wrap.className = 'hl-wrap';
    pre.className = 'hl-pre'; pre.setAttribute('aria-hidden', 'true'); pre.dir = 'ltr';
    ['fontFamily', 'fontSize', 'lineHeight', 'tabSize', 'paddingTop', 'paddingRight', 'paddingBottom', 'paddingLeft'].forEach(function (p) { pre.style[p] = cs[p]; });
    pre.style.borderTop = cs.borderTopWidth + ' solid transparent';
    ta.parentNode.insertBefore(wrap, ta); wrap.appendChild(pre); wrap.appendChild(ta);
    ta.classList.add('hl-ta');
    function refresh() { pre.innerHTML = html(ta.value, getLang()) + '\n'; pre.scrollTop = ta.scrollTop; pre.scrollLeft = ta.scrollLeft; }
    var d = Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value');
    Object.defineProperty(ta, 'value', { configurable: true, get: function () { return d.get.call(ta); }, set: function (v) { d.set.call(ta, v); refresh(); } });
    ta.addEventListener('input', refresh);
    ta.addEventListener('scroll', function () { pre.scrollTop = ta.scrollTop; pre.scrollLeft = ta.scrollLeft; });
    refresh();
    return refresh;
  }
  window.kodHL = { html: html, attach: attach };
})();
