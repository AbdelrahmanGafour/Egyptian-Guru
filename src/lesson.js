/* Egyptian Guru OOP lessons: one idea per screen, "guess the output" and the line-by-line object player. */
(function () {
  var $ = function (s, el) { return (el || document).querySelector(s); };
  var $$ = function (s, el) { return [].slice.call((el || document).querySelectorAll(s)); };
  var el = function (tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; };
  var still = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- one language for the whole course ---------- */
  var root = document.documentElement;
  $$('[data-pick]').forEach(function (b) {
    if (b.dataset.pick === root.dataset.code) b.setAttribute('aria-current', 'true');
    b.addEventListener('click', function () {
      try { localStorage.setItem('oop:lang', b.dataset.pick); localStorage.setItem('lang', b.dataset.pick); } catch (e) {}
      root.dataset.code = b.dataset.pick;
      root.classList.remove('choosing');
      if ($('.screens')) { location.reload(); return; } // the editors and players start again in the new language
      $$('[data-pick]').forEach(function (x) { if (x === b) x.setAttribute('aria-current', 'true'); else x.removeAttribute('aria-current'); });
      var h = $('.mylang'); h.tabIndex = -1; h.focus({ preventScroll: true });
      h.scrollIntoView({ block: 'center' });
    });
  });
  $$('.change-lang').forEach(function (b) {
    b.addEventListener('click', function () {
      root.classList.add('choosing');
      window.scrollTo(0, 0);
      ($('[data-pick][aria-current]') || $('[data-pick]')).focus();
    });
  });
  var code = root.dataset.code;

  /* ---------- screens ---------- */
  $$('.screens').forEach(function (art) {
    var screens = $$('.screen', art), tabs = $$('.stations a', art), at = 0;
    var bar = $('.walkbar', art), prev = $('.w-prev', bar), next = $('.w-next', bar), count = $('.w-count', bar), all = $('.w-all', art);
    art.classList.add('paged');
    bar.hidden = false; all.hidden = false;

    function show(i, move) {
      at = Math.max(0, Math.min(screens.length - 1, i));
      screens.forEach(function (s, n) { s.classList.toggle('on', n === at); });
      tabs.forEach(function (t, n) {
        if (n === at) t.setAttribute('aria-current', 'step'); else t.removeAttribute('aria-current');
        if (n < at) t.classList.add('seen');
      });
      art.classList.toggle('inside', at > 0);
      art.classList.toggle('last', at === screens.length - 1);
      prev.disabled = at === 0;
      next.hidden = at === screens.length - 1;
      if (!next.hidden) $('b', next).textContent = screens[at + 1].dataset.name;
      count.textContent = (at + 1) + ' من ' + screens.length;
      var tab = tabs[at], strip = tab.closest('.stations');
      strip.scrollLeft += tab.getBoundingClientRect().left - strip.getBoundingClientRect().left - (strip.clientWidth - tab.offsetWidth) / 2;
      if (move) {
        window.scrollTo({ top: Math.max(0, screens[at].getBoundingClientRect().top + window.pageYOffset - strip.offsetHeight - 64 - 20), behavior: 'auto' });
        var h = $('h2', screens[at]);
        h.tabIndex = -1; h.focus({ preventScroll: true });
      }
      window.dispatchEvent(new Event('resize')); // the reading bar and the editors measure again
    }
    function go(i) {
      show(i, true);
      history.pushState(null, '', '#' + screens[at].id);
    }
    function fromHash() {
      var target = location.hash.length > 1 && document.getElementById(decodeURIComponent(location.hash.slice(1)));
      var s = target && target.closest('.screen');
      return s ? screens.indexOf(s) : 0;
    }
    prev.addEventListener('click', function () { go(at - 1); });
    next.addEventListener('click', function () { go(at + 1); });
    tabs.forEach(function (t, n) {
      t.addEventListener('click', function (ev) { if (!art.classList.contains('paged')) return; ev.preventDefault(); go(n); });
    });
    window.addEventListener('popstate', function () { show(fromHash(), true); });
    all.addEventListener('click', function () {
      var paged = art.classList.toggle('paged');
      bar.hidden = !paged;
      all.textContent = paged ? 'اعرض الدرس كله في صفحة' : 'ارجع لخطوة خطوة';
    });
    function solved() {
      screens.forEach(function (s, n) { if ($('.challenge.solved', s)) tabs[n].classList.add('solved'); });
    }
    document.addEventListener('kod:challenge', solved);
    solved();
    show(fromHash(), location.hash.length > 1);
  });

  /* ---------- guess the output before you see it ---------- */
  $$('.guess').forEach(function (box) {
    box.classList.add('covered');
    var b = $('.guess-btn', box);
    b.addEventListener('click', function () {
      $$('.guess', box.closest('.codeset') || box.parentNode).forEach(function (g) { g.classList.remove('covered'); });
    });
  });

  /* ---------- the player ---------- */
  function rich(line, text) { // `code` parts of a sentence
    text.split('`').forEach(function (part, i) {
      if (!part) return;
      if (i % 2) { var c = el('code', '', part); c.dir = 'ltr'; line.appendChild(c); } else line.appendChild(document.createTextNode(part));
    });
  }
  function rows(parent, data, old) {
    Object.keys(data).forEach(function (k) {
      var r = el('div', 'tr-row' + (old && old[k] === data[k] ? '' : ' new'));
      r.appendChild(el('span', 'tr-k', k));
      r.appendChild(el('span', 'tr-v' + (data[k].indexOf('→ ') === 0 ? ' tr-ref' : ''), data[k]));
      parent.appendChild(r);
    });
  }
  function card(title, tag, data, old, cls) {
    var c = el('div', 'tr-card ' + (cls || '') + (old === undefined ? ' born' : ''));
    var h = el('div', 'tr-h'); h.appendChild(el('b', '', title)); if (tag) h.appendChild(el('small', '', tag));
    c.appendChild(h); rows(c, data, old || {});
    return c;
  }

  function player(box) {
    var data = JSON.parse($('.tdata[data-lang="' + code + '"]', box).textContent), steps = data.steps, at = 0, timer = null;
    data.code.split('\n').forEach(function (ln) { var li = el('li'); li.innerHTML = window.kodHL.html(ln, code) || ' '; $('.tr-code', box).appendChild(li); });
    var lines = $$('.tr-code li', box), say = $('.tr-say', box), mem = $('.tr-mem', box), out = $('.tr-out code', box);
    var prev = $('.tr-prev', box), next = $('.tr-next', box), play = $('.tr-play', box), range = $('input[type=range]', box), count = $('.tr-count', box);
    range.max = steps.length - 1;

    function show(i) {
      at = Math.max(0, Math.min(steps.length - 1, i));
      var s = steps[at], p = at ? steps[at - 1] : { m: {}, v: {}, o: {}, c: {}, f: '' };
      lines.forEach(function (l, n) { l.classList.toggle('now', n + 1 === s.l); });
      var pre = $('.tr-code', box), now = lines[s.l - 1];
      if (now) pre.scrollTop = now.offsetTop - pre.offsetTop - pre.clientHeight / 2 + now.offsetHeight;
      say.textContent = '';
      s.say.forEach(function (t) { var li = el('li'); rich(li, t); say.appendChild(li); });
      mem.textContent = '';
      if (Object.keys(s.m).length) mem.appendChild(card('المتغيرات', '', s.m, p.m, 'vars'));
      if (s.f) mem.appendChild(card(s.f + '()', 'جوه الدالة', s.v, p.f === s.f ? p.v : {}, 'inner'));
      Object.keys(s.c).forEach(function (k) { mem.appendChild(card(k, 'مشترك في الـ class', s.c[k], p.c[k] || (at ? undefined : {}), 'shared')); });
      Object.keys(s.o).forEach(function (k) { mem.appendChild(card(k, 'object', s.o[k] || {}, p.o[k], 'obj')); });
      out.textContent = data.out.slice(0, s.n);
      range.value = at;
      count.textContent = (at + 1) + ' / ' + steps.length;
      prev.disabled = at === 0; next.disabled = at === steps.length - 1;
      if (next.disabled) stop();
    }
    function stop() { clearInterval(timer); timer = null; play.textContent = '▶ شغّل لوحده'; }
    prev.addEventListener('click', function () { stop(); show(at - 1); });
    next.addEventListener('click', function () { stop(); show(at + 1); });
    range.addEventListener('input', function () { stop(); show(+range.value); });
    play.addEventListener('click', function () {
      if (timer) return stop();
      if (at === steps.length - 1) show(0);
      play.textContent = '❚❚ وقّف';
      timer = setInterval(function () { show(at + 1); }, still ? 2600 : 1800);
    });
    show(0);
  }
  $$('details.trace').forEach(function (d) {
    if (!$('.tdata[data-lang="' + code + '"]', d)) { d.remove(); return; }
    d.addEventListener('toggle', function () {
      if (!d.open || d.dataset.ready) return;
      d.dataset.ready = '1';
      player(d);
      $$('.guess', d.closest('.screen')).forEach(function (g) { g.classList.remove('covered'); }); // the player shows the output anyway
    });
  });
})();
