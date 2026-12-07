/* ==========================================================================
   „Frag den Heini“ – Chat-Assistent von HEINAND Immobilien
   Schwebender Button unten rechts + Chatfenster. Spricht mit /api/heini.
   Der Gesprächsverlauf liegt nur im Browser (sessionStorage) und wird beim
   Schließen des Tabs verworfen.
   ========================================================================== */
(function () {
  'use strict';
  if (window.__heiniLoaded) return;
  window.__heiniLoaded = true;

  var STORE_KEY = 'heini_chat_v1';
  var OPEN_KEY = 'heini_open_v1';
  var TEASER_KEY = 'heini_teaser_seen_v1';
  var MAX_INPUT = 1000;

  var GREETING =
    'Hallo, ich bin **Heini**, der digitale Assistent von HEINAND Immobilien. ' +
    'Ich helfe Ihnen, die passende Leistung zu finden, beantworte Fragen rund um Verwaltung und Verkauf ' +
    'und unterstütze Sie, wenn Sie einen Schaden melden möchten. Wobei kann ich helfen?';

  var QUICK = [
    'Welche Leistungen bieten Sie an?',
    'Ich möchte einen Schaden melden',
    'Ich möchte meine Immobilie verkaufen',
    'Sind Sie in meinem Ort tätig?'
  ];

  // Pfad zum Seiten-Root (für Links und Logo), aus dem eigenen <script src> ableiten.
  var scriptEl = document.currentScript || document.querySelector('script[src*="heini.js"]');
  var root = scriptEl ? scriptEl.getAttribute('src').replace(/js\/heini\.js.*$/, '') : '';

  function load(key, fallback) {
    try { var v = sessionStorage.getItem(key); return v ? JSON.parse(v) : fallback; } catch (e) { return fallback; }
  }
  function save(key, val) {
    try { sessionStorage.setItem(key, JSON.stringify(val)); } catch (e) { /* egal */ }
  }

  var history = load(STORE_KEY, []);
  var busy = false;

  // ---------- Mini-Markdown: nur Fett, Links (intern, tel:, mailto:, portal), Listen, Zeilen ----------
  function esc(s) {
    return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }
  function safeHref(url) {
    url = url.trim();
    if (/^\/(?!\/)/.test(url)) return url;                       // interne Seite
    if (/^(tel:|mailto:)/i.test(url)) return url;
    if (/^https:\/\/(www\.|portal\.)?heinand\.de(\/|$)/i.test(url)) return url;
    return null;
  }
  function inline(text) {
    var out = esc(text);
    out = out.replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, function (m, label, url) {
      var href = safeHref(url.replace(/&amp;/g, '&'));
      if (!href) return label;
      var external = /^https?:/i.test(href);
      if (href.charAt(0) === '/') {
        // Saubere URLs (/leistungen/mietverwaltung) funktionieren auf Vercel direkt.
        href = href;
      }
      return '<a href="' + esc(href) + '"' + (external ? ' target="_blank" rel="noopener"' : '') + '>' + label + '</a>';
    });
    out = out.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
    return out;
  }
  function render(md) {
    var lines = String(md).split(/\r?\n/);
    var html = '', inList = false;
    lines.forEach(function (line) {
      var m = line.match(/^\s*[-*•]\s+(.*)$/) || line.match(/^\s*\d+[.)]\s+(.*)$/);
      if (m) {
        if (!inList) { html += '<ul>'; inList = true; }
        html += '<li>' + inline(m[1]) + '</li>';
      } else {
        if (inList) { html += '</ul>'; inList = false; }
        if (line.trim()) html += '<p>' + inline(line) + '</p>';
      }
    });
    if (inList) html += '</ul>';
    return html;
  }

  // ---------- DOM ----------
  var wrap = document.createElement('div');
  wrap.className = 'heini';
  wrap.innerHTML =
    '<div class="heini-teaser" hidden>' +
      '<button type="button" class="heini-teaser-close" aria-label="Hinweis schließen">&times;</button>' +
      '<strong>Frag den Heini!</strong><span>Fragen zu Verwaltung, Verkauf oder einem Schaden? Ich helfe sofort.</span>' +
    '</div>' +
    '<button type="button" class="heini-launcher" aria-expanded="false" aria-controls="heini-panel">' +
      '<span class="heini-avatar" aria-hidden="true"><img src="' + root + 'assets/mark-white.png" alt=""></span>' +
      '<span class="heini-launcher-label">Frag den Heini</span>' +
    '</button>' +
    '<section class="heini-panel" id="heini-panel" role="dialog" aria-label="Chat mit Heini" hidden>' +
      '<header class="heini-head">' +
        '<span class="heini-avatar" aria-hidden="true"><img src="' + root + 'assets/mark-white.png" alt=""></span>' +
        '<div class="heini-title"><strong>Heini</strong><span>KI-Assistent von HEINAND Immobilien</span></div>' +
        '<button type="button" class="heini-reset" title="Neues Gespräch" aria-label="Neues Gespräch beginnen">' +
          '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 12a9 9 0 1 0 3-6.7"/><path d="M3 4v5h5"/></svg>' +
        '</button>' +
        '<button type="button" class="heini-close" aria-label="Chat schließen">&times;</button>' +
      '</header>' +
      '<div class="heini-log" aria-live="polite"></div>' +
      '<div class="heini-quick"></div>' +
      '<form class="heini-form" autocomplete="off">' +
        '<label class="sr-only" for="heini-input">Ihre Nachricht an Heini</label>' +
        '<textarea id="heini-input" rows="1" maxlength="' + MAX_INPUT + '" placeholder="Ihre Frage an Heini …"></textarea>' +
        '<button type="submit" class="heini-send" aria-label="Senden">' +
          '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 2L11 13"/><path d="M22 2l-7 20-4-9-9-4z"/></svg>' +
        '</button>' +
      '</form>' +
      '<p class="heini-note">Heini ist eine KI und kann sich irren. Bitte keine sensiblen Daten eingeben. ' +
        'Bei akuter Gefahr: Notruf 112. <a href="' + root + 'datenschutz.html#heini">Datenschutz</a></p>' +
    '</section>';
  document.body.appendChild(wrap);

  var launcher = wrap.querySelector('.heini-launcher');
  var panel = wrap.querySelector('.heini-panel');
  var log = wrap.querySelector('.heini-log');
  var quick = wrap.querySelector('.heini-quick');
  var form = wrap.querySelector('.heini-form');
  var input = wrap.querySelector('#heini-input');
  var teaser = wrap.querySelector('.heini-teaser');

  function bubble(role, content, isHtml) {
    var div = document.createElement('div');
    div.className = 'heini-msg heini-msg-' + role;
    div.innerHTML = isHtml ? content : render(content);
    log.appendChild(div);
    log.scrollTop = log.scrollHeight;
    return div;
  }

  function renderAll() {
    log.innerHTML = '';
    bubble('assistant', GREETING);
    history.forEach(function (m) { bubble(m.role, m.content); });
    renderQuick();
  }

  function renderQuick() {
    quick.innerHTML = '';
    if (history.length) { quick.hidden = true; return; }
    quick.hidden = false;
    QUICK.forEach(function (q) {
      var b = document.createElement('button');
      b.type = 'button';
      b.textContent = q;
      b.addEventListener('click', function () { send(q); });
      quick.appendChild(b);
    });
  }

  function setOpen(open) {
    panel.hidden = !open;
    wrap.classList.toggle('is-open', open);
    launcher.setAttribute('aria-expanded', open ? 'true' : 'false');
    save(OPEN_KEY, open);
    if (open) {
      hideTeaser();
      setTimeout(function () { input.focus(); log.scrollTop = log.scrollHeight; }, 50);
    }
  }

  function hideTeaser() {
    teaser.hidden = true;
    save(TEASER_KEY, true);
  }

  function send(text) {
    text = String(text || '').trim().slice(0, MAX_INPUT);
    if (!text || busy) return;
    busy = true;
    history.push({ role: 'user', content: text });
    save(STORE_KEY, history);
    bubble('user', text);
    quick.hidden = true;
    input.value = '';
    autoGrow();
    var typing = bubble('assistant', '<span class="heini-typing"><i></i><i></i><i></i></span>', true);

    fetch(root + 'api/heini', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ messages: history.slice(-16) })
    })
      .then(function (r) { return r.json().catch(function () { return {}; }); })
      .then(function (data) {
        var reply = (data && data.reply) ||
          'Entschuldigung, da ist etwas schiefgelaufen. Sie erreichen uns unter [06131 - 6248240](tel:+4961316248240) oder über das [Kontaktformular](/kontakt).';
        typing.remove();
        history.push({ role: 'assistant', content: reply });
        save(STORE_KEY, history);
        bubble('assistant', reply);
      })
      .catch(function () {
        typing.remove();
        bubble('assistant', 'Ich bin gerade nicht erreichbar. Bitte rufen Sie uns an unter [06131 - 6248240](tel:+4961316248240) oder nutzen Sie das [Kontaktformular](/kontakt).');
      })
      .then(function () { busy = false; input.focus(); });
  }

  function autoGrow() {
    input.style.height = 'auto';
    input.style.height = Math.min(input.scrollHeight, 120) + 'px';
  }

  launcher.addEventListener('click', function () { setOpen(panel.hidden); });
  wrap.querySelector('.heini-close').addEventListener('click', function () { setOpen(false); launcher.focus(); });
  wrap.querySelector('.heini-reset').addEventListener('click', function () {
    history = [];
    save(STORE_KEY, history);
    renderAll();
    input.focus();
  });
  teaser.addEventListener('click', function (e) {
    if (e.target.closest('.heini-teaser-close')) { hideTeaser(); return; }
    setOpen(true);
  });
  form.addEventListener('submit', function (e) { e.preventDefault(); send(input.value); });
  input.addEventListener('input', autoGrow);
  input.addEventListener('keydown', function (e) {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send(input.value); }
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && !panel.hidden) setOpen(false);
  });

  // Andere Elemente auf der Seite können Heini öffnen: <a data-open-heini> bzw. mit Startfrage data-heini-ask="…"
  document.addEventListener('click', function (e) {
    var t = e.target.closest('[data-open-heini]');
    if (!t) return;
    e.preventDefault();
    setOpen(true);
    var ask = t.getAttribute('data-heini-ask');
    if (ask && !history.length) send(ask);
  });

  renderAll();
  if (load(OPEN_KEY, false)) setOpen(true);

  // Kurzer Hinweis „Frag den Heini!“ einmal pro Sitzung nach ein paar Sekunden.
  if (!load(TEASER_KEY, false) && !load(OPEN_KEY, false)) {
    setTimeout(function () {
      if (panel.hidden && !document.querySelector('.cookie-banner.open')) teaser.hidden = false;
    }, 6000);
  }
})();
