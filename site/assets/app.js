(function () {
  // reading progress bar: fills as the page scrolls
  var bar = document.createElement("div");
  bar.id = "readbar";
  bar.setAttribute("role", "progressbar");
  bar.setAttribute("aria-label", "تقدّم القراءة");
  bar.setAttribute("aria-valuemin", "0");
  bar.setAttribute("aria-valuemax", "100");
  bar.innerHTML = "<i></i>";
  document.body.appendChild(bar);
  var readFill = bar.firstChild, readTick = false;
  function paintReadBar() {
    readTick = false;
    var d = document.documentElement, max = d.scrollHeight - d.clientHeight;
    var p = max > 0 ? Math.min(1, Math.max(0, (window.pageYOffset || d.scrollTop) / max)) : 0;
    readFill.style.transform = "scaleX(" + p + ")";
    bar.setAttribute("aria-valuenow", Math.round(p * 100));
  }
  function queueReadBar() { if (!readTick) { readTick = true; requestAnimationFrame(paintReadBar); } }
  window.addEventListener("scroll", queueReadBar, { passive: true });
  window.addEventListener("resize", queueReadBar);
  window.addEventListener("load", paintReadBar);
  paintReadBar();
  var root = document.documentElement;
  var $ = function (s, el) { return (el || document).querySelector(s); };
  var $$ = function (s, el) { return [].slice.call((el || document).querySelectorAll(s)); };
  var save = function (k, v) { try { localStorage.setItem(k, v); } catch (e) {} };
  var load = function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } };
  var base = document.body.dataset.base || '';
  var page = document.body.dataset.page || '';

  /* ---------- theme + menu ---------- */
  var theme = $('#theme');
  function label() {
    var text = root.dataset.theme === 'dark' ? 'Light mode' : 'Dark mode';
    var a = 'viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"';
    theme.innerHTML = root.dataset.theme === 'dark'
      ? '<svg ' + a + '><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'
      : '<svg ' + a + '><path d="M20 14.5A8.5 8.5 0 0 1 9.5 4 8.5 8.5 0 1 0 20 14.5z"/></svg>';
    theme.title = text;
    theme.setAttribute('aria-label', text);
  }
  theme.addEventListener('click', function () {
    root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
    save('theme', root.dataset.theme);
    label();
  });
  label();

  var menu = $('#menu'), side = $('#side'), scrim = $('#scrim'), scroller = $('.side-scroll', side);
  function toggleSide(open) {
    side.classList.toggle('open', open);
    scrim.hidden = !open;
    menu.setAttribute('aria-expanded', open);
  }
  menu.addEventListener('click', function () { toggleSide(!side.classList.contains('open')); });
  scrim.addEventListener('click', function () { toggleSide(false); });
  document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape') toggleSide(false); });
  var current = $('[aria-current]', side);
  if (current && scroller.scrollHeight > scroller.clientHeight) scroller.scrollTop = Math.max(0, current.offsetTop - scroller.clientHeight / 2);

  /* ---------- code: language tabs + copy ---------- */
  function pick(lang) {
    $$('[data-tabs]').forEach(function (box) {
      $$('[role=tab]', box).forEach(function (t) { t.setAttribute('aria-selected', t.dataset.lang === lang); });
      $$('[role=tabpanel]', box).forEach(function (p) { p.hidden = p.dataset.lang !== lang; });
    });
  }
  $$('[role=tab]').forEach(function (t) {
    t.addEventListener('click', function () { pick(t.dataset.lang); save('lang', t.dataset.lang); });
  });
  if (load('lang') && $('[role=tab][data-lang="' + load('lang') + '"]')) pick(load('lang'));

  $$('.copy').forEach(function (button) {
    var name = button.textContent;
    button.addEventListener('click', function () {
      var scope = button.closest('.pane') || button.closest('.code');
      var code = $('[role=tabpanel]:not([hidden]) pre code', scope) || $('pre code', scope);
      var done = function (msg) {
        button.textContent = msg;
        setTimeout(function () { button.textContent = name; }, 1600);
      };
      var fallback = function () {
        var range = document.createRange();
        range.selectNodeContents(code);
        getSelection().removeAllRanges();
        getSelection().addRange(range);
        done(document.execCommand('copy') ? 'اتنسخ' : 'حدد الكود واعمله copy');
      };
      if (navigator.clipboard) navigator.clipboard.writeText(code.textContent).then(function () { done('اتنسخ'); }, fallback);
      else fallback();
    });
  });

  /* ---------- scenes: step by step ---------- */
  $$('.scene .play').forEach(function (button) {
    var fig = button.closest('.scene'), timers = [];
    var links = $$('.link', fig), name = button.textContent;
    function clear() { $$('.now', fig).forEach(function (n) { n.classList.remove('now'); }); }
    function stop() {
      timers.forEach(clearTimeout); timers = []; clear();
      fig.classList.remove('playing');
      links.forEach(function (l) { l.classList.remove('on'); });
      button.textContent = name;
    }
    button.addEventListener('click', function () {
      if (timers.length) return stop();
      fig.classList.add('playing');
      button.textContent = 'وقّف';
      links.forEach(function (l, i) {
        timers.push(setTimeout(function () {
          clear();
          l.classList.add('on', 'now');
          $('.node[data-i="' + l.dataset.to + '"]', fig).classList.add('now');
        }, i * 1100));
      });
      timers.push(setTimeout(stop, links.length * 1100 + 600));
    });
  });

  /* ---------- "on real data" pictures ---------- */
  $$('.pic .run').forEach(function (button) {
    var fig = button.closest('.pic'), timers = [];
    button.addEventListener('click', function () {
      timers.forEach(clearTimeout);
      fig.classList.add('hide-hl', 'hide-out');
      timers = [
        setTimeout(function () { fig.classList.remove('hide-hl'); }, 900),
        setTimeout(function () { fig.classList.remove('hide-out'); }, 2200)
      ];
    });
  });

  /* ---------- progress: lessons done, quiz scores, where I stopped ---------- */
  var lessons = window.LESSONS || [];
  function readSet() {
    try { return JSON.parse(load('kod:done') || '[]'); } catch (e) { return []; }
  }
  function writeSet(list) { save('kod:done', JSON.stringify(list)); }
  var done = readSet();

  function paint() {
    $$('#side a[data-id]').forEach(function (a) { a.classList.toggle('done', done.indexOf(a.dataset.id) > -1); });
    var totals = {}, total = 0, count = 0;
    lessons.forEach(function (id) {
      var c = id.split('/')[0];
      totals[c] = totals[c] || [0, 0];
      totals[c][1]++; total++;
      if (done.indexOf(id) > -1) { totals[c][0]++; count++; }
    });
    $$('.prog').forEach(function (el) {
      var t = totals[el.dataset.course] || [0, 0];
      el.textContent = t[0] + '/' + t[1];
    });
    $$('.meter').forEach(function (m) {
      var t = totals[m.dataset.course] || [0, 1];
      m.hidden = !t[0];
      $('i', m).style.width = Math.round(100 * t[0] / t[1]) + '%';
      $('span', m).textContent = 'خلصت ' + t[0] + ' من ' + t[1] + ' درس';
    });
    $$('.done').forEach(function (b) { b.setAttribute('aria-pressed', done.indexOf(b.dataset.id) > -1); });
    var overall = $('.overall');
    if (overall && count) { overall.hidden = false; overall.textContent = 'إجمالي تقدمك: ' + count + ' من ' + total + ' درس'; }
  }
  function mark(id, on) {
    var i = done.indexOf(id);
    if (on && i < 0) done.push(id);
    if (!on && i > -1) done.splice(i, 1);
    writeSet(done);
    paint();
  }
  $$('.done').forEach(function (b) {
    b.addEventListener('click', function () { mark(b.dataset.id, b.getAttribute('aria-pressed') !== 'true'); });
  });
  paint();

  if (lessons.indexOf(page) > -1) save('kod:last', page);
  var resume = $('.resume');
  if (resume) {
    var last = load('kod:last');
    if (last && (window.TITLES || {})[last]) {
      var a = $('a', resume);
      a.href = last + '.html';
      a.textContent = 'افتح درس ' + window.TITLES[last];
      resume.hidden = false;
      $('.newcomer').hidden = true;
    }
  }

  /* ---------- quiz ---------- */
  $$('.quiz').forEach(function (box) {
    var qs = $$('.qn', box), score = $('.score', box), retry = $('.retry', box);
    var answered = 0, right = 0;
    function reset() {
      answered = 0; right = 0;
      qs.forEach(function (q) {
        $$('.opt', q).forEach(function (o) { o.disabled = false; o.classList.remove('right', 'wrong'); });
        $('.why', q).hidden = true;
      });
      score.hidden = true; retry.hidden = true;
    }
    qs.forEach(function (q) {
      $$('.opt', q).forEach(function (o) {
        o.addEventListener('click', function () {
          $$('.opt', q).forEach(function (x) {
            x.disabled = true;
            if (x.dataset.ok === '1') x.classList.add('right');
          });
          if (o.dataset.ok === '1') right++; else o.classList.add('wrong');
          $('.why', q).hidden = false;
          answered++;
          if (answered === qs.length) {
            score.hidden = false; retry.hidden = false;
            var pass = right * 3 >= qs.length * 2;
            score.textContent = 'نتيجتك ' + right + ' من ' + qs.length + (pass ? '. ممتاز، الدرس اتحسب إنه خلص.' : '. راجع الدرس وجرّب تاني.');
            save('kod:quiz:' + box.dataset.id, String(Math.max(right, +(load('kod:quiz:' + box.dataset.id) || 0))));
            if (pass) mark(box.dataset.id, true);
          }
        });
      });
    });
    retry.addEventListener('click', function () { reset(); box.scrollIntoView({ behavior: 'smooth', block: 'start' }); });
  });

  /* ---------- SQL boxes (sql.js loaded on first run) ---------- */
  var engine = null;
  function loadEngine(cb) {
    if (engine) return cb(engine);
    var s = document.createElement('script');
    s.src = base + 'assets/sqlengine.js?v=fe3b803434';
    s.onload = function () {
      window.makeSqlEngine().then(function (e) { engine = e; cb(e); }, function (err) { cb(null, err); });
    };
    s.onerror = function () { cb(null, new Error('مقدرتش أحمّل محرك SQL')); };
    document.head.appendChild(s);
  }
  function cellText(v) { return v === null ? null : String(v); }
  function table(res) {
    var wrap = document.createElement('div'); wrap.className = 'scroll'; wrap.tabIndex = 0; wrap.dir = 'ltr';
    var t = document.createElement('table'); t.className = 'grid';
    var head = document.createElement('tr');
    res.columns.forEach(function (c) { var th = document.createElement('th'); th.textContent = c; head.appendChild(th); });
    var thead = document.createElement('thead'); thead.appendChild(head); t.appendChild(thead);
    var tb = document.createElement('tbody');
    res.values.slice(0, 200).forEach(function (r) {
      var tr = document.createElement('tr');
      r.forEach(function (v) {
        var td = document.createElement('td');
        if (v === null) { var i = document.createElement('i'); i.className = 'nul'; i.textContent = 'NULL'; td.appendChild(i); }
        else td.textContent = cellText(v);
        tr.appendChild(td);
      });
      tb.appendChild(tr);
    });
    t.appendChild(tb); wrap.appendChild(t);
    return wrap;
  }
  $$('.sqlbox').forEach(function (box) {
    var ta = $('textarea', box), out = $('.sqlout', box), original = ta.value;
    kodHL.attach(ta, function () { return 'sql'; });
    function say(cls, text) { var p = document.createElement('p'); p.className = cls; p.textContent = text; p.dir = 'ltr'; return p; }
    $('.go', box).addEventListener('click', function () {
      out.textContent = 'بيشتغل…';
      loadEngine(function (eng, err) {
        out.textContent = '';
        if (!eng) return out.appendChild(say('err', String(err && err.message || err)));
        var r = eng.run(ta.value);
        if (r.error) return out.appendChild(say('err', r.error));
        if (!r.results.length) return out.appendChild(say('ok', 'اتنفذ. ' + (r.changes ? r.changes + ' rows اتغيّرت.' : '')));
        r.results.forEach(function (res) {
          out.appendChild(table(res));
          var more = res.values.length - 200;
          out.appendChild(say('more', res.values.length + ' rows' + (more > 0 ? ' (عرضنا أول 200)' : '')));
        });
      });
    });
    var reset = $('.reset', box);
    if (reset) reset.addEventListener('click', function () { ta.value = original; out.textContent = ''; });
    var fresh = $('.fresh', box);
    if (fresh) fresh.addEventListener('click', function () {
      loadEngine(function (eng) { if (eng) { eng.reset(); out.textContent = ''; out.appendChild(say('ok', 'الـ database رجعت زي أول مرة.')); } });
    });
    ta.addEventListener('keydown', function (ev) {
      if ((ev.ctrlKey || ev.metaKey) && ev.key === 'Enter') { ev.preventDefault(); $('.go', box).click(); }
    });
  });
  $$('.pg .ex').forEach(function (b) {
    b.addEventListener('click', function () {
      var ta = $('.sqlbox textarea'); ta.value = b.dataset.sql; ta.focus();
    });
  });

  /* ---------- search ---------- */
  function norm(s) {
    return s.toLowerCase().replace(/[ً-ْ]/g, '').replace(/[أإآ]/g, 'ا').replace(/ة/g, 'ه').replace(/ى/g, 'ي');
  }
  var q = $('#q'), results = $('#results'), active = -1;
  var data = window.SEARCH.map(function (d) { return { d: d, head: norm(d.t + ' ' + d.s), all: norm(d.t + ' ' + d.s + ' ' + d.k) }; });
  q.addEventListener('input', function () {
    var words = norm(q.value).split(/\s+/).filter(Boolean);
    results.hidden = !words.length;
    results.textContent = '';
    active = -1;
    if (!words.length) return;
    var has = function (text) { return words.every(function (w) { return text.indexOf(w) > -1; }); };
    var found = data.filter(function (x) { return has(x.all); })
      .sort(function (a, b) { return has(b.head) - has(a.head); }).slice(0, 8);
    found.forEach(function (x) {
      var li = document.createElement('li'), a = document.createElement('a'), small = document.createElement('small');
      var crumb = document.createElement('span'); crumb.className = 'crumb'; crumb.textContent = x.d.c;
      a.href = base + x.d.u; a.textContent = x.d.t; small.textContent = x.d.s;
      a.appendChild(crumb); a.appendChild(small); li.appendChild(a); results.appendChild(li);
    });
    if (!found.length) results.innerHTML = '<li class="none">مفيش نتايج. جرّب اسم الـ pattern أو الأمر بالإنجليزي، أو كلمة من المشكلة.</li>';
  });
  q.addEventListener('keydown', function (ev) {
    var links = $$('a', results);
    if (ev.key === 'Escape') { results.hidden = true; return; }
    if (!links.length) return;
    if (ev.key === 'ArrowDown' || ev.key === 'ArrowUp') {
      ev.preventDefault();
      active = (active + (ev.key === 'ArrowDown' ? 1 : -1) + links.length) % links.length;
      links.forEach(function (a, i) { a.classList.toggle('active', i === active); });
      links[active].scrollIntoView({ block: 'nearest' });
    }
    if (ev.key === 'Enter') { ev.preventDefault(); location.href = links[Math.max(active, 0)].href; }
  });
  document.addEventListener('click', function (ev) { if (!ev.target.closest('.search')) results.hidden = true; });
})();
