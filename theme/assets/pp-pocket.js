/* pp-pocket.js: the travel pages' browser engine (window.PP), used through client_code/pocket.py.
   - PP.clip(lang, group, id): plays one of the app's own recordings (theme/assets/pv-<lang>-<group>.json, made by
     tools/voices.py). From the saved pack first (IndexedDB), else from the site. Resolves 'ok', 'none' or 'error'.
   - PP.packSave / packList / packDelete / packRead: the offline pocket pack, kept in this browser only.
   - PP.fit(node): the biggest type that fits its box (Show it big). PP.full(on): full screen.
   - PP.saveText(name, type, text): a file the app writes itself (the calendar file). PP.share(...): share sheet or copy.
   Test hooks: PP_TEST.silent skips the sound, PP.lastClip says what would have played and from where. */
(function () {
  'use strict';
  var PP = window.PP = window.PP || {}, DB = 'parapeet-pocket', mem = {}, loading = {};

  function open() {
    return new Promise(function (ok, no) {
      if (!window.indexedDB) return no(new Error('no storage'));
      var r = indexedDB.open(DB, 1);
      r.onupgradeneeded = function () { r.result.createObjectStore('packs', { keyPath: 'key' }); };
      r.onsuccess = function () { ok(r.result); };
      r.onerror = function () { no(r.error); };
    });
  }
  function store(mode, fn) {
    return open().then(function (db) {
      return new Promise(function (ok, no) {
        var t = db.transaction('packs', mode), out = fn(t.objectStore('packs'));
        t.oncomplete = function () { db.close(); ok(out && out.result); };
        t.onerror = t.onabort = function () { db.close(); no(t.error); };
      });
    });
  }

  function asset(lang, group) { return '_/theme/pv-' + lang + '-' + group + '.json'; }
  /* one group of recordings: memory, then the saved pack, then the site */
  function group(lang, name) {
    var k = lang + '|' + name;
    if (mem[k]) return Promise.resolve(mem[k]);
    if (loading[k]) return loading[k];
    loading[k] = store('readonly', function (s) { return s.get(lang); }).catch(function () { return null; }).then(function (p) {
      if (p && p.groups && p.groups[name]) return { clips: p.groups[name], from: 'pack' };
      return fetch(asset(lang, name)).then(function (r) { if (!r.ok) throw new Error('missing'); return r.json(); })
        .then(function (c) { return { clips: c, from: 'site' }; });
    }).then(function (g) { mem[k] = g; delete loading[k]; return g; }, function (e) { delete loading[k]; throw e; });
    return loading[k];
  }
  PP.clip = function (lang, name, id, speed) {
    return group(lang, name).then(function (g) {
      var b = g.clips[id];
      PP.lastClip = { id: id, from: b ? g.from : 'none', bytes: b ? b.length : 0 };
      return b ? PP.play('data:audio/mpeg;base64,' + b, 1, speed || null) : 'none';
    }, function () { PP.lastClip = { id: id, from: 'none', bytes: 0 }; return 'none'; });
  };

  function size(o) { var n = 0; Object.keys(o).forEach(function (g) { Object.keys(o[g]).forEach(function (k) { n += o[g][k].length; }); }); return n; }
  /* Save the recordings of these groups plus `data` (text, as JSON) for one language. {ok, bytes, saved} or {ok: false}. */
  PP.packSave = function (lang, groups, data, extra) {
    var out = {}, clips = 0;
    return Promise.all(groups.map(function (g) {
      return fetch(asset(lang, g)).then(function (r) { if (!r.ok) throw new Error('download'); return r.json(); }).then(function (c) { out[g] = c; });
    })).then(function () {
      if (extra) out.library = JSON.parse(extra);
      Object.keys(out).forEach(function (g) { clips += Object.keys(out[g]).length; });
      var row = { key: lang, saved: new Date().toISOString(), bytes: size(out) + data.length, clips: clips, groups: out, data: data };
      return store('readwrite', function (s) { return s.put(row); }).then(function () {
        try { if (navigator.storage && navigator.storage.persist) navigator.storage.persist(); } catch (e) {}
        Object.keys(mem).forEach(function (k) { if (k.indexOf(lang + '|') === 0) delete mem[k]; });
        return { ok: true, bytes: row.bytes, saved: row.saved, clips: clips, error: '' };
      });
    }).catch(function (e) {
      return { ok: false, bytes: 0, saved: '', clips: 0, error: e && e.name === 'QuotaExceededError' ? 'full' : (e && e.message) || 'error' };
    });
  };
  PP.packList = function () {
    return store('readonly', function (s) { return s.getAll(); }).then(function (rows) {
      return (rows || []).map(function (r) { return { lang: r.key, saved: r.saved, bytes: r.bytes, clips: r.clips }; });
    }, function () { return []; });
  };
  PP.packRead = function (lang) {
    return store('readonly', function (s) { return s.get(lang); }).then(function (r) { return r ? r.data : ''; }, function () { return ''; });
  };
  PP.packDelete = function (lang) {
    Object.keys(mem).forEach(function (k) { if (k.indexOf(lang + '|') === 0) delete mem[k]; });
    return store('readwrite', function (s) { return s.delete(lang); }).then(function () { return true; }, function () { return false; });
  };

  /* the largest type size at which the text still fits its box, words unbroken */
  PP.fit = function (node, min, max) {
    var box = node && node.parentElement;
    if (!box) return 0;
    var lo = min || 24, hi = max || 260, mid;
    function fits(px) {
      node.style.fontSize = px + 'px';
      return node.scrollHeight <= box.clientHeight + 1 && node.scrollWidth <= box.clientWidth + 1;
    }
    while (hi - lo > 1) { mid = Math.floor((lo + hi) / 2); if (fits(mid)) lo = mid; else hi = mid; }
    fits(lo);
    return lo;
  };
  PP.full = function (on) {
    try {
      var d = document, e = d.documentElement, p;
      if (on && e.requestFullscreen && !d.fullscreenElement) p = e.requestFullscreen();
      if (!on && d.fullscreenElement) p = d.exitFullscreen();
      if (p && p.catch) p.catch(function () {});
    } catch (x) {}
  };

  PP.saveText = function (name, type, text) {
    var a = document.createElement('a'), u = URL.createObjectURL(new Blob([text], { type: type + ';charset=utf-8' }));
    PP.lastFile = { name: name, text: text };
    a.href = u; a.download = name; document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(u); }, 4000);
  };
  /* 'shared', 'copied', 'closed' or 'failed' */
  PP.share = function (title, text, url) {
    if (navigator.share && !(window.PP_TEST || {}).silent) {
      return navigator.share({ title: title, text: text, url: url }).then(function () { return 'shared'; },
        function (e) { return e && e.name === 'AbortError' ? 'closed' : copy(url); });
    }
    return copy(url);
  };
  function copy(url) {
    return (navigator.clipboard ? navigator.clipboard.writeText(url) : Promise.reject()).then(function () { return 'copied'; }, function () { return 'failed'; });
  }
})();
