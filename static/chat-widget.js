/*! Martial Web Studios chat widget. (c) 2026 Martial Systems LLC. All rights reserved. */
(function () {
  'use strict';
  if (window.__mwsChat) return;
  window.__mwsChat = 1;
  var d = document, w = window;
  var me = d.currentScript || d.querySelector('script[data-mws-chat]');
  var ds = (me && me.dataset) || {};
  var attrs = {};
  ['business', 'accent', 'greeting', 'endpoint', 'config', 'position', 'demo', 'bottom', 'bottomNarrow', 'narrow'].forEach(function (k) { if (ds[k]) attrs[k] = ds[k]; });
  function merge(extra) { return Object.assign({ business: d.title || 'us', accent: '#1f4f8a', endpoint: '/api/chat', position: 'right', bottom: '16px', narrow: '480px' }, extra, attrs, w.MWSChatConfig || {}); }
  var cfg = merge({});
  var demo = cfg.demo === true || cfg.demo === 'true' ||
    (cfg.demo !== false && cfg.demo !== 'false' && w.location.hostname.indexOf('github.io') !== -1);
  var P = 'mws-chat';
  var side = cfg.position === 'left' ? 'left' : 'right';
  var low = cfg.bottomNarrow || cfg.bottom;
  // Lift the button (and panel) above a site's own fixed bottom bar on narrow screens.
  function lift(sel, add) {
    return '.' + P + sel + '{bottom:calc(' + cfg.bottom + add + ')}@media (max-width:' + cfg.narrow + '){.' + P + sel + '{bottom:calc(' + low + add + ')}}';
  }

  // Page load: one small fixed button. Fixed positioning, so nothing on the page moves.
  var css = d.createElement('style');
  css.textContent = lift('-btn', '') + '.' + P + '-btn{position:fixed;' + side + ':16px;z-index:2147483000;width:56px;height:56px;border-radius:50%;border:0;padding:0;background:' + cfg.accent + ';color:#fff;box-shadow:0 4px 14px rgba(0,0,0,.25);cursor:pointer;display:flex;align-items:center;justify-content:center}.' + P + '-btn:focus-visible{outline:3px solid #fff;box-shadow:0 0 0 6px ' + cfg.accent + '}.' + P + '-btn svg{width:26px;height:26px}@media print{.' + P + '-btn{display:none}}';
  d.head.appendChild(css);
  var btn = d.createElement('button');
  btn.type = 'button';
  btn.className = P + '-btn';
  btn.setAttribute('aria-label', 'Chat with ' + cfg.business);
  btn.setAttribute('aria-haspopup', 'dialog');
  btn.setAttribute('aria-expanded', 'false');
  btn.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="currentColor" d="M4 4h16a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H9l-5 4v-4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2zm3 6.5a1.5 1.5 0 1 0 0 .01zm5 0a1.5 1.5 0 1 0 0 .01zm5 0a1.5 1.5 0 1 0 0 .01z"/></svg>';
  btn.addEventListener('click', toggle, { once: false });
  (d.body ? Promise.resolve() : new Promise(function (r) { d.addEventListener('DOMContentLoaded', r); }))
    .then(function () { d.body.appendChild(btn); });

  var panel, log, input, form, sendBtn, opened = false, busy = false, built = null;
  var history = [], lead = { sent: false, name: '', phone: '', email: '' };

  function toggle() { opened ? close() : open(); }

  function open() {
    (built || (built = build())).then(function () {
      opened = true;
      panel.hidden = false;
      btn.setAttribute('aria-expanded', 'true');
      d.addEventListener('keydown', onKey, true);
      input.focus();
    });
  }

  function close() {
    if (!panel) return;
    opened = false;
    panel.hidden = true;
    btn.setAttribute('aria-expanded', 'false');
    d.removeEventListener('keydown', onKey, true);
    btn.focus();
  }

  // First click only: optional JSON config, then styles, panel DOM and listeners.
  function build() {
    var load = cfg.config
      ? fetch(cfg.config, { credentials: 'same-origin' }).then(function (r) { return r.ok ? r.json() : {}; })
          .catch(function () { return {}; })
      : Promise.resolve({});
    return load.then(function (extra) {
      cfg = merge(extra || {});
      var a = cfg.accent;
      var s = d.createElement('style');
      s.id = P + '-css';
      s.textContent = [
        lift('', ' + 68px'),
        '.' + P + '{position:fixed;' + side + ':16px;z-index:2147483001;width:min(370px,calc(100vw - 32px));height:min(540px,calc(100vh - 140px));display:flex;flex-direction:column;background:#fff;color:#1b1b1b;border-radius:14px;box-shadow:0 12px 40px rgba(0,0,0,.28);font:16px/1.45 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;overflow:hidden;animation:' + P + '-in .18s ease-out}',
        '.' + P + '[hidden]{display:none}',
        '@keyframes ' + P + '-in{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}',
        '@media (prefers-reduced-motion:reduce){.' + P + '{animation:none}}',
        '.' + P + ' *{box-sizing:border-box}',
        '.' + P + '-head{display:flex;align-items:center;gap:8px;padding:12px 14px;background:' + a + ';color:#fff}',
        '.' + P + '-head h2{margin:0;font-size:16px;font-weight:600;flex:1;color:#fff;font-family:inherit}',
        '.' + P + '-x{background:transparent;border:0;color:#fff;font-size:26px;line-height:1;width:44px;height:44px;margin:-8px -8px -8px 0;cursor:pointer;border-radius:8px}',
        '.' + P + '-x:focus-visible,.' + P + '-send:focus-visible{outline:3px solid #1b1b1b;outline-offset:2px}',
        '.' + P + '-note{margin:0;padding:6px 14px;font-size:13px;background:#f3f3f3;color:#3d3d3d;border-bottom:1px solid #e2e2e2}',
        '.' + P + '-log{flex:1;overflow-y:auto;padding:12px 14px;display:flex;flex-direction:column;gap:8px;overscroll-behavior:contain}',
        '.' + P + '-m{max-width:85%;padding:8px 12px;border-radius:12px;white-space:pre-wrap;overflow-wrap:anywhere;margin:0}',
        '.' + P + '-bot{align-self:flex-start;background:#f0f0f0;color:#1b1b1b;border-bottom-left-radius:4px}',
        '.' + P + '-me{align-self:flex-end;background:' + a + ';color:#fff;border-bottom-right-radius:4px}',
        '.' + P + '-form{display:flex;gap:8px;padding:10px;border-top:1px solid #e2e2e2;margin:0}',
        '.' + P + '-form input{flex:1;min-width:0;font:inherit;font-size:16px;padding:10px 12px;border:1px solid #767676;border-radius:10px;color:#1b1b1b;background:#fff}',
        '.' + P + '-form input:focus{outline:2px solid ' + a + ';outline-offset:1px}',
        '.' + P + '-send{font:inherit;font-weight:600;padding:0 16px;min-height:44px;border:0;border-radius:10px;background:' + a + ';color:#fff;cursor:pointer}',
        '.' + P + '-send[disabled]{opacity:.6;cursor:default}',
        '.' + P + '-sr{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}',
        '@media (max-width:480px){.' + P + '{' + side + ':0;bottom:0!important;width:100vw;height:min(88vh,100%);border-radius:14px 14px 0 0}}',
        '@media print{.' + P + '{display:none}}'
      ].join('');
      d.head.appendChild(s);

      panel = d.createElement('div');
      panel.className = P;
      panel.id = P + '-panel';
      panel.hidden = true;
      panel.setAttribute('role', 'dialog');
      panel.setAttribute('aria-modal', 'true');
      panel.setAttribute('aria-labelledby', P + '-title');
      panel.innerHTML =
        '<div class="' + P + '-head"><h2 id="' + P + '-title"></h2>' +
        '<button type="button" class="' + P + '-x" aria-label="Close chat">&times;</button></div>' +
        (demo ? '<p class="' + P + '-note">Demo: sample replies, nothing is sent.</p>' : '') +
        (cfg.notice ? '<p class="' + P + '-note ' + P + '-notice"></p>' : '') +
        '<div class="' + P + '-log" role="log" aria-live="polite" aria-relevant="additions" tabindex="0" aria-label="Chat messages"></div>' +
        '<form class="' + P + '-form"><label class="' + P + '-sr" for="' + P + '-in">Type your message</label>' +
        '<input id="' + P + '-in" type="text" autocomplete="off" maxlength="500" placeholder="Type a question">' +
        '<button type="submit" class="' + P + '-send">Send</button></form>';
      panel.querySelector('h2').textContent = 'Chat with ' + cfg.business;
      if (cfg.notice) panel.querySelector('.' + P + '-notice').textContent = cfg.notice;
      log = panel.querySelector('.' + P + '-log');
      form = panel.querySelector('form');
      input = panel.querySelector('input');
      sendBtn = panel.querySelector('.' + P + '-send');
      panel.querySelector('.' + P + '-x').addEventListener('click', close);
      form.addEventListener('submit', onSubmit);
      d.body.appendChild(panel);
      add('bot', cfg.greeting || ('Hi! Ask me anything about ' + cfg.business + '.'));
    });
  }


  function onKey(e) {
    if (!opened) return;
    if (e.key === 'Escape') { e.preventDefault(); close(); return; }
    if (e.key !== 'Tab') return;
    var f = [].filter.call(panel.querySelectorAll('button,input,[tabindex="0"]'), function (el) { return !el.disabled; });
    if (!f.length) return;
    var first = f[0], last = f[f.length - 1], cur = d.activeElement;
    if (!panel.contains(cur)) { e.preventDefault(); first.focus(); }
    else if (e.shiftKey && cur === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && cur === last) { e.preventDefault(); first.focus(); }
  }

  function add(who, text) {
    var p = d.createElement('p');
    p.className = P + '-m ' + P + '-' + who;
    if (who === 'me') { var sr = d.createElement('span'); sr.className = P + '-sr'; sr.textContent = 'You: '; p.appendChild(sr); }
    p.appendChild(d.createTextNode(text));
    log.appendChild(p);
    log.scrollTop = log.scrollHeight;
  }

  function onSubmit(e) {
    e.preventDefault();
    var text = input.value.trim().slice(0, 500);
    if (!text || busy) return;
    input.value = '';
    add('me', text);
    history.push({ role: 'user', content: text });
    sniff(text);
    busy = true; sendBtn.disabled = true;
    (demo ? demoReply(text) : liveReply()).then(function (reply) {
      history.push({ role: 'assistant', content: reply });
      add('bot', reply);
    }).then(function () { busy = false; sendBtn.disabled = false; input.focus(); });
  }

  // Pull contact details out of what the visitor typed.
  var EMAIL = /[^\s@<>()]+@[^\s@<>()]+\.[a-z]{2,}/i;
  var PHONE = /(\+?1[\s.-]?)?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}/;
  var NAME = /\b(?:my name is|this is|name's|name is)\s+([a-z][a-z'-]+(?:\s+[a-z][a-z'-]+)?)/i;
  var NAME2 = /\b(?:i am|i'm|im)\s+([a-z][a-z'-]+(?:\s+[a-z][a-z'-]+)?)/i;
  var INTENT = /\b(quote|estimate|appointment|appt|book|schedule|call ?back|call me|inspection|consult)/i;
  var NOT_NAME = /^(looking|worried|calling about|sorry|thinking|curious|hoping|needing|wanting|available|free|busy|done|ready|able|going|getting|interested|wondering|trying|calling|here|not|just|a|an|the|new|sick|having|in|at|on|so|very|good|fine|ok)\b/i;
  function sniff(t) {
    var m;
    if (!lead.email && (m = t.match(EMAIL))) lead.email = m[0];
    if (!lead.phone && (m = t.match(PHONE))) lead.phone = m[0];
    if (!lead.name && ((m = t.match(NAME)) || ((EMAIL.test(t) || PHONE.test(t)) && (m = t.match(NAME2)))) && !NOT_NAME.test(m[1])) lead.name = cap(m[1].replace(/\s+(and|my|at|phone|number|email)$/i, ''));
    if (!lead.name && (lead.phone || lead.email)) {
      var rest = t.replace(EMAIL, '').replace(PHONE, '').replace(/[,;:.!]/g, ' ').trim();
      if (/^[a-z][a-z'-]+(\s+[a-z][a-z'-]+)?$/i.test(rest) && !NOT_NAME.test(rest)) lead.name = cap(rest);
    }
  }
  function cap(x) { return x.replace(/\b\w/g, function (c) { return c.toUpperCase(); }); }
  function hasLead() { return !lead.sent && !!(lead.phone || (lead.email && !cfg.phoneOnly)) && !!(lead.name || history.some(function (h) { return h.role === 'user' && INTENT.test(h.content); })); }

  function liveReply() {
    var ctl = w.AbortController ? new AbortController() : null;
    var t = setTimeout(function () { ctl && ctl.abort(); }, 20000);
    return fetch(cfg.endpoint, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ messages: history.slice(-12), page: w.location.pathname, leadSent: lead.sent }),
      signal: ctl && ctl.signal
    }).then(function (r) { return r.json().catch(function () { return {}; }); })
      .then(function (j) {
        if (j.lead) lead.sent = true;
        return j.reply || j.error || 'Sorry, chat is unavailable right now.';
      })
      .catch(function () { return 'Sorry, chat is unavailable right now. Please call us instead.'; })
      .then(function (x) { clearTimeout(t); return x; });
  }

  // github.io demos: canned answers by keyword, never calls the endpoint.
  function demoReply(text) {
    var low = text.toLowerCase().replace(/[\u2018\u2019]/g, "'"), best = null, score = 0;
    (cfg.answers || []).forEach(function (qa) {
      var s = 0;
      (qa.k || []).forEach(function (k) {
        if (new RegExp('(^|[^a-z0-9])' + k.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + (k.length < 4 ? '($|[^a-z0-9])' : '')).test(low)) s += k.length > 4 ? 2 : 1;
      });
      if (qa.priority && s) s += 100;
      if (s > score) { score = s; best = qa; }
    });
    var reply;
    if (best && best.priority) reply = best.a;
    else if (hasLead()) {
      lead.sent = true;
      reply = (cfg.leadThanks || 'Thanks{name}! On the live site, your details would go straight to the team by email and they would get back to you soon.')
        .replace('{name}', lead.name ? ', ' + lead.name : '');
    } else if (INTENT.test(text) && score < 2) reply = cfg.leadAsk || 'Happy to help with that. What is your name and the best phone number or email to reach you?';
    else if (best) reply = best.a;
    else if (INTENT.test(text)) reply = cfg.leadAsk || 'Happy to help with that. What is your name and the best phone number or email to reach you?';
    else reply = cfg.fallback || 'I am not sure about that one. Please call us and we will be glad to help.';
    return new Promise(function (r) { setTimeout(function () { r(reply); }, 450); });
  }
})();
