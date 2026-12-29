/* Egyptian Guru playground: an editor + run button for the OOP course.
   JavaScript runs in a Worker (offline). TypeScript and Python run in the browser once their engines are loaded from a CDN.
   PHP, Java, C# and C++ run on the public Judge0 CE service, which needs the internet.
   Boxes: data-mode = example (code of the lesson), challenge (starter + auto-check), free (playground page). */
(function () {
  'use strict';
  var $ = function (s, el) { return (el || document).querySelector(s); };
  var $$ = function (s, el) { return [].slice.call((el || document).querySelectorAll(s)); };
  var save = function (k, v) { try { localStorage.setItem(k, v); } catch (e) {} };
  var load = function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } };
  var base = document.body.dataset.base || '';
  var page = document.body.dataset.page || '';

  var LANGS = [['php', 'PHP', 'php'], ['python', 'Python', 'python'], ['js', 'JavaScript', 'javascript'], ['ts', 'TypeScript', 'typescript'],
               ['java', 'Java', 'java'], ['cs', 'C#', 'csharp'], ['cpp', 'C++', 'cplusplus']];
  var JUDGE = 'https://ce.judge0.com/submissions?base64_encoded=true&wait=true&fields=stdout,stderr,compile_output,message,status';
  var JUDGE_ID = { php: 98, python: 109, js: 102, ts: 101, java: 91, cs: 51, cpp: 105 };
  var PYODIDE = 'https://cdn.jsdelivr.net/pyodide/v0.26.4/full/';
  var TSURL = 'https://cdn.jsdelivr.net/npm/typescript@5.6.2/lib/typescript.js';
  var BLANK = {
    php: '<?php\n\necho "Hello, OOP!", PHP_EOL;\n',
    python: 'print("Hello, OOP!")\n',
    js: 'console.log("Hello, OOP!");\n',
    ts: 'const msg: string = "Hello, OOP!";\nconsole.log(msg);\n',
    java: 'public class Main {\n    public static void main(String[] args) {\n        System.out.println("Hello, OOP!");\n    }\n}\n',
    cs: 'using System;\n\nclass Program\n{\n    static void Main()\n    {\n        Console.WriteLine("Hello, OOP!");\n    }\n}\n',
    cpp: '#include <iostream>\n\nint main() {\n    std::cout << "Hello, OOP!" << std::endl;\n}\n'
  };

  /* ---------- engines ---------- */
  function b64(s) {
    var bytes = new TextEncoder().encode(s), t = '';
    bytes.forEach(function (x) { t += String.fromCharCode(x); });
    return btoa(t);
  }
  function unb64(s) {
    if (!s) return '';
    var t = atob(s), a = new Uint8Array(t.length);
    for (var i = 0; i < t.length; i++) a[i] = t.charCodeAt(i);
    return new TextDecoder().decode(a);
  }
  var scripts = {};
  function loadScript(url) {
    if (!scripts[url]) scripts[url] = new Promise(function (ok, bad) {
      var s = document.createElement('script');
      s.src = url; s.onload = ok; s.onerror = function () { delete scripts[url]; bad(new Error('load ' + url)); };
      document.head.appendChild(s);
    });
    return scripts[url];
  }

  function runJS(code) {
    return new Promise(function (resolve) {
      var src = 'var out=[];var fmt=function(a){return a.map(function(x){if(typeof x==="string")return x;try{return typeof x==="object"&&x!==null?JSON.stringify(x):String(x)}catch(e){return String(x)}}).join(" ")};' +
        'console.log=console.info=console.warn=console.error=function(){out.push(fmt([].slice.call(arguments)))};' +
        'onmessage=function(m){try{(0,eval)(m.data);postMessage({out:out.join("\\n")})}catch(e){postMessage({out:out.join("\\n"),err:String(e&&e.stack||e).split("\\n").slice(0,4).join("\\n")})}}';
      var url = URL.createObjectURL(new Blob([src], { type: 'text/javascript' }));
      var w = new Worker(url), timer = setTimeout(function () {
        w.terminate(); URL.revokeObjectURL(url);
        resolve({ out: '', err: 'الكود خد أكتر من 5 ثواني واتوقف (يمكن loop مبتخلصش).', via: 'المتصفح' });
      }, 5000);
      w.onmessage = function (m) { clearTimeout(timer); w.terminate(); URL.revokeObjectURL(url); m.data.via = 'المتصفح'; resolve(m.data); };
      w.onerror = function (ev) { clearTimeout(timer); w.terminate(); URL.revokeObjectURL(url); resolve({ out: '', err: ev.message, via: 'المتصفح' }); };
      w.postMessage(code);
    });
  }

  var pyReady = null;
  function runPython(code) {
    pyReady = pyReady || loadScript(PYODIDE + 'pyodide.js').then(function () { return window.loadPyodide({ indexURL: PYODIDE }); });
    return pyReady.then(function (py) {
      var out = [];
      py.setStdout({ batched: function (s) { out.push(s); } });
      py.setStderr({ batched: function (s) { out.push(s); } });
      return py.runPythonAsync(code, { globals: py.toPy({}) }).then(function () {
        return { out: out.join('\n'), via: 'المتصفح (Pyodide)' };
      }, function (err) {
        var lines = String(err.message || err).trim().split('\n');
        return { out: out.join('\n'), err: lines.slice(-4).join('\n'), via: 'المتصفح (Pyodide)' };
      });
    }, function () { pyReady = null; return runJudge('python', code); });
  }

  function runTS(code) {
    return loadScript(TSURL).then(function () {
      var r = window.ts.transpileModule(code, { reportDiagnostics: true, compilerOptions: { target: 'ES2020', module: 'ESNext' } });
      if (r.diagnostics && r.diagnostics.length) {
        var d = r.diagnostics[0];
        return { out: '', err: 'خطأ في الكتابة: ' + window.ts.flattenDiagnosticMessageText(d.messageText, '\n'), via: 'المتصفح (TypeScript)' };
      }
      return runJS(r.outputText).then(function (res) { res.via = 'المتصفح (TypeScript)'; return res; });
    }, function () { return runJudge('ts', code); });
  }

  function runJudge(lang, code) {
    return fetch(JUDGE, {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ language_id: JUDGE_ID[lang], source_code: b64(code), stdin: '' })
    }).then(function (r) {
      if (!r.ok) throw new Error('HTTP ' + r.status);
      return r.json();
    }).then(function (r) {
      var out = unb64(r.stdout), err = unb64(r.compile_output) || unb64(r.stderr) || unb64(r.message);
      if (r.status && r.status.id === 3) err = '';
      if (r.status && r.status.id === 5) err = 'الكود خد وقت أطول من المسموح.';
      return { out: out, err: err.trim().split('\n').slice(0, 12).join('\n'), via: 'سيرفر خارجي (Judge0)' };
    }).catch(function () {
      return { out: '', err: 'مقدرتش أوصل لسيرفر التشغيل. اتأكد إن النت شغال وجرّب تاني. الكود ده (' + lang + ') محتاج إنترنت.', offline: true, via: '' };
    });
  }

  function execute(lang, code) {
    if (lang === 'js') return runJS(code);
    if (lang === 'python') return runPython(code);
    if (lang === 'ts') return runTS(code);
    return runJudge(lang, code);
  }

  var norm = function (s) { return String(s || '').replace(/\r\n/g, '\n').split('\n').map(function (l) { return l.replace(/\s+$/, ''); }).join('\n').trim(); };

  /* ---------- the box ---------- */
  function build(box) {
    var mode = box.dataset.mode, data = null, id = page + '#' + mode, codes = {}, current = 'php', hintAt = 0, backup = null, token = 0;
    if (mode === 'challenge') {
      data = JSON.parse($('.cdata', box).textContent);
      id = data.id + '#ch';
      box.dataset.cid = data.id; // the script tag is replaced below, so remember the id here
    }
    var mine = page.indexOf('oop/') === 0 && page !== 'oop/playground' && document.documentElement.dataset.code; // lessons use the chosen language only
    var pref = mine || load('lang');
    current = LANGS.some(function (l) { return l[0] === pref; }) ? pref : 'php';
    if (mode === 'example') {
      var shown = $('[role=tab][aria-selected=true]', box.closest('details').previousElementSibling);
      if (shown) current = shown.dataset.lang;
    }
    if (mine) box.classList.add('one-lang');
    var hints = data && (data.hints[current] || data.hints);

    box.classList.add('ready');
    box.innerHTML =
      '<div class="cb-bar"><div class="cb-tabs" role="tablist" aria-label="لغة الـ playground">' +
      LANGS.map(function (l) {
        return '<button type="button" role="tab" class="lang" data-lang="' + l[0] + '" data-tip="' + l[1] + '" aria-label="' + l[1] + '"><img src="' + base + 'assets/lang/' + l[2] + '.svg" width="25" height="25" alt="" aria-hidden="true"></button>';
      }).join('') + '</div><span class="cb-engine"></span></div>' +
      '<textarea class="cb-ed" dir="ltr" spellcheck="false" autocapitalize="off" autocomplete="off" aria-label="محرر الكود" rows="12"></textarea>' +
      '<div class="cb-run"><button type="button" class="cb-go">▶ شغّل <small>Ctrl+Enter</small></button>' +
      (mode === 'challenge' ? '<button type="button" class="cb-hint">لمحة</button><button type="button" class="cb-sol">شوف الحل</button>' : '') +
      '<button type="button" class="cb-reset">رجّع الأصل</button><span class="cb-status" role="status" aria-live="polite"></span></div>' +
      '<p class="cb-hintbox" hidden></p>' +
      '<pre class="cb-out out" dir="ltr" aria-live="polite" hidden></pre>' +
      '<p class="cb-verdict" role="status" hidden></p>';

    var ed = $('.cb-ed', box), out = $('.cb-out', box), status = $('.cb-status', box), verdict = $('.cb-verdict', box), engine = $('.cb-engine', box);
    var go = $('.cb-go', box), hintBox = $('.cb-hintbox', box);

    kodHL.attach(ed, function () { return current; });

    function original(lang) {
      if (mode === 'challenge') return data.starter[lang] || '';
      if (mode === 'example') {
        var panel = $('[data-lang="' + lang + '"] pre code', box.closest('details').previousElementSibling);
        return panel ? panel.textContent : '';
      }
      var sel = $('#tpl'), ex = window.OOP_EX && sel && sel.value && window.OOP_EX[sel.value];
      return (ex && ex[lang]) || BLANK[lang];
    }
    function key(lang) { return 'kod:pg:' + id + (mode === 'free' ? '' : '') + ':' + lang; }
    function put(lang) {
      var mine = codes[lang];
      if (mine == null) mine = load(key(lang));
      ed.value = mine != null ? mine : original(lang);
      codes[lang] = ed.value;
    }
    function select(lang) {
      if (backup == null && current in codes) codes[current] = ed.value;
      current = lang;
      $$('.cb-tabs .lang', box).forEach(function (b) { b.setAttribute('aria-selected', b.dataset.lang === lang); });
      put(lang);
      var via = lang === 'js' ? 'بيشتغل في المتصفح' : lang === 'php' || lang === 'java' || lang === 'cs' || lang === 'cpp' ? 'بيشتغل على سيرفر (محتاج إنترنت)' : 'بيشتغل في المتصفح';
      engine.textContent = via;
      out.hidden = true; verdict.hidden = true;
    }

    $$('.cb-tabs .lang', box).forEach(function (b) {
      b.addEventListener('click', function () { if (backup != null) restore(); select(b.dataset.lang); save('lang', b.dataset.lang); });
    });
    ed.addEventListener('input', function () { codes[current] = ed.value; if (backup == null) save(key(current), ed.value); });
    ed.addEventListener('keydown', function (ev) {
      if (ev.key === 'Tab' && !ev.ctrlKey && !ev.metaKey) {
        ev.preventDefault();
        var s = ed.selectionStart, t = ed.selectionEnd;
        ed.setRangeText('    ', s, t, 'end');
        ed.dispatchEvent(new Event('input'));
      } else if (ev.key === 'Enter' && (ev.ctrlKey || ev.metaKey)) {
        ev.preventDefault(); run();
      } else if (ev.key === 'Enter' && !ev.shiftKey) {
        var before = ed.value.slice(0, ed.selectionStart), line = before.slice(before.lastIndexOf('\n') + 1);
        var indent = (line.match(/^\s*/) || [''])[0] + (/[{(:\[]\s*$/.test(line) ? '    ' : '');
        if (indent) { ev.preventDefault(); ed.setRangeText('\n' + indent, ed.selectionStart, ed.selectionEnd, 'end'); ed.dispatchEvent(new Event('input')); }
      }
    });

    function show(text, cls) { out.hidden = false; out.className = 'cb-out out' + (cls ? ' ' + cls : ''); out.textContent = text; }

    function run() {
      var mine = ++token, lang = current;
      go.disabled = true; verdict.hidden = true;
      status.textContent = lang === 'python' || lang === 'ts' ? 'بيجهّز المحرك أول مرة، ممكن ياخد ثواني…' : 'بيشتغل…';
      execute(lang, ed.value).then(function (r) {
        if (mine !== token) return;
        go.disabled = false; status.textContent = r.via ? 'اشتغل عن طريق: ' + r.via : '';
        var text = r.out || '';
        if (r.err) text += (text ? '\n\n' : '') + r.err;
        show(text || '(مفيش output. استخدم print أو echo أو console.log)', r.err ? 'err' : '');
        if (mode === 'challenge' && !r.offline) check(r);
      });
    }

    function check(r) {
      verdict.hidden = false;
      if (r.err) { verdict.className = 'cb-verdict bad'; verdict.textContent = 'فيه error في الكود. اقرا الرسالة فوق وصلّحها وجرّب تاني.'; return; }
      if (norm(r.out) === norm(data.expected)) {
        verdict.className = 'cb-verdict good';
        verdict.textContent = '✓ برافو! الـ output مطابق للمطلوب.';
        save('kod:ch:' + data.id, '1');
        document.dispatchEvent(new CustomEvent('kod:challenge', { detail: data.id }));
      } else {
        verdict.className = 'cb-verdict bad';
        var exp = norm(data.expected).split('\n'), got = norm(r.out).split('\n'), at = 0;
        while (at < exp.length && exp[at] === got[at]) at++;
        verdict.textContent = 'لسه مش مطابق. أول اختلاف في السطر ' + (at + 1) + ': المطلوب «' + (exp[at] || '(مفيش سطر)') + '» واللي طلع «' + (got[at] || '(مفيش سطر)') + '».';
      }
    }

    function restore() {
      ed.value = backup; codes[current] = backup; backup = null;
      $('.cb-sol', box).textContent = 'شوف الحل';
    }

    go.addEventListener('click', run);
    $('.cb-reset', box).addEventListener('click', function () {
      backup = null; codes[current] = original(current); ed.value = codes[current];
      try { localStorage.removeItem(key(current)); } catch (e) {}
      out.hidden = true; verdict.hidden = true; status.textContent = '';
      if (mode === 'challenge') { var s = $('.cb-sol', box); s.textContent = 'شوف الحل'; }
    });
    if (mode === 'challenge') {
      $('.cb-hint', box).addEventListener('click', function () {
        if (!hints.length) { hintBox.hidden = false; hintBox.textContent = 'فكّر في الـ output المطلوب وارجع للكود فوق.'; return; }
        hintBox.hidden = false;
        hintBox.textContent = 'لمحة ' + (hintAt + 1) + ' من ' + hints.length + ': ' + hints[hintAt];
        hintAt = (hintAt + 1) % hints.length;
      });
      $('.cb-sol', box).addEventListener('click', function () {
        var b = $('.cb-sol', box);
        if (backup != null) { restore(); return; }
        backup = ed.value;
        ed.value = data.solution[current] || '';
        b.textContent = 'ارجع لكودك';
      });
    }
    if (mode === 'free') {
      var sel = $('#tpl');
      if (sel) sel.addEventListener('change', function () {
        LANGS.forEach(function (l) { delete codes[l[0]]; try { localStorage.removeItem(key(l[0])); } catch (e) {} });
        put(current); out.hidden = true; verdict.hidden = true;
      });
    }
    select(current);
  }

  $$('.vsdemo').forEach(function (d) {
    var max = 2, say = $('.vsd-step', d), next = $('.vsd-next', d);
    function show() {
      var s = +d.dataset.step;
      $$('[data-from]', d).forEach(function (el) { el.hidden = s < +el.dataset.from; });
      $$('[data-until]', d).forEach(function (el) { el.hidden = s > +el.dataset.until; });
      $$('[data-at]', d).forEach(function (el) { el.hidden = s !== +el.dataset.at; });
      say.textContent = 'خطوة ' + (s + 1) + ' من ' + (max + 1);
      next.disabled = s >= max;
    }
    next.addEventListener('click', function () { d.dataset.step = Math.min(max, +d.dataset.step + 1); show(); });
    $('.vsd-reset', d).addEventListener('click', function () { d.dataset.step = 0; show(); });
    show();
  });
  $$('.cbox').forEach(function (box) {
    if (box.dataset.mode === 'example') {
      var d = box.closest('details');
      d.addEventListener('toggle', function () { if (d.open && !box.classList.contains('ready')) build(box); });
    } else build(box);
  });
  $$('.challenge').forEach(function (sec) {
    var id = $('.cbox', sec).dataset.cid;
    if (id && load('kod:ch:' + id)) sec.classList.add('solved');
  });
  document.addEventListener('kod:challenge', function (ev) {
    $$('.challenge').forEach(function (sec) {
      if ($('.cbox', sec).dataset.cid === ev.detail) sec.classList.add('solved');
    });
  });
})();
