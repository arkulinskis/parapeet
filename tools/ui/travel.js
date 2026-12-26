/* The travel round as a guest, in all three languages: answers drill, big screen, postcard, trip + calendar file, bingo,
   three speeds, Quebec page, wrong mood check, pocket pack on the device. Resolves to {ok, log}. */
(async function () {
  const log = [], sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const $ = (s) => Array.from(document.querySelectorAll(s)).find(vis), $$ = (s) => Array.from(document.querySelectorAll(s)).filter(vis);
  function vis(e) { return !!(e && (e.offsetParent || e.getClientRects().length)); }
  const txt = (e) => (e ? e.textContent.trim().replace(/\s+/g, ' ') : '');
  async function until(fn, what, ms) {
    const end = Date.now() + (ms || 20000);
    while (Date.now() < end) { try { const v = fn(); if (v) return v; } catch (e) {} await sleep(120); }
    throw new Error('timed out waiting for: ' + what);
  }
  const ok = (c, m) => { log.push((c ? 'ok    ' : 'WRONG ') + m); };
  const btn = (t, root) => $$((root || '') + ' button').find((b) => txt(b) === t || (t instanceof RegExp && t.test(txt(b))));
  async function go(hash, ready) { window.UI_READY = false; location.hash = hash; await until(() => window.UI_READY && ready(), hash); await sleep(250); }
  function type(input, value) { input.focus(); input.value = value; input.dispatchEvent(new Event('input', { bubbles: true })); input.dispatchEvent(new Event('change', { bubbles: true })); }
  const heard = async (what) => { await until(() => window.PP.lastClip, 'sound: ' + what, 8000); const c = window.PP.lastClip; window.PP.lastClip = null; return c; };
  try {
    window.PP_TEST = Object.assign(window.PP_TEST || {}, { silent: true });
    await until(() => window.UI_READY && $('.pn-hero-text, .anvil-role-pn-hero-text'), 'landing', 60000);
    const names = { fr: 'Français', es: 'Español', it: 'Italiano' };
    for (const lang of ['fr', 'es', 'it']) {
      await go('#landing', () => $('.anvil-role-pn-hero-text'));
      const before = txt($('.anvil-role-pn-hero-text'));
      $$('.anvil-role-lp-langs button').find((b) => txt(b).indexOf(names[lang]) >= 0).click(); await sleep(900);
      ok(lang === 'fr' || txt($('.anvil-role-pn-hero-text')) !== before, lang + ' landing sentence: ' + txt($('.anvil-role-pn-hero-text')));
      const seen = new Set();
      for (const c of $$('.anvil-role-pn-moods button')) { c.click(); await sleep(260); seen.add(txt($('.anvil-role-pn-hero-text'))); }
      ok(seen.size === 10, lang + ' ten moods give ' + seen.size + ' sentences');
      window.PP.lastClip = null;
      // the drill: a wrong word, then the right one
      await go('#replies/station', () => $('.pn-drill') && $$('.anvil-role-pn-choices button').length);
      for (let n = 0; n < 3; n++) {
        const play = btn(/Hear their answer|Hear it again|Again/, '.pn-them'); if (play) play.click();
        const clip = await heard(lang + ' answer');
        const all = $$('.anvil-role-pn-choices button').map(txt);
        ok(all.length >= 3 && new Set(all).size === all.length, lang + ' answer ' + (n + 1) + ' choices: ' + all.join(' / ') + '  sound: ' + JSON.stringify(clip).slice(0, 90));
        const field = $('.pn-type input'); type(field, 'zzqx'); btn('Check', '.pn-them').click(); await sleep(350);
        ok(/no|not|isn/i.test(txt($('.anvil-role-pn-drill-verdict'))) , lang + ' nonsense refused: ' + txt($('.anvil-role-pn-drill-verdict')));
        for (let k = 0; k < 4; k++) { const c = $$('.anvil-role-pn-choices button')[k]; if (c) c.click(); await sleep(250); if (btn(/Next answer|Finish|See/, '.pn-them')) break; }
        ok(!!$('.anvil-role-pn-answer'), lang + ' words shown: ' + txt($('.anvil-role-pn-answer')) + ' | ' + txt($('.anvil-role-pn-drill-verdict')));
        const nx = btn(/Next answer|Finish|See/, '.pn-them'); nx.click(); await sleep(400);
      }
      ok(!!btn('Again', '.pn-them'), lang + ' drill ends: ' + $$('.pn-them').map(txt).join(' '));
      // big
      await go('#big/' + lang + '/station', () => txt($('.pn-big-text')));
      const s1 = txt($('.pn-big-text')); const box = $('.pn-big-text').getBoundingClientRect();
      ok(box.width <= innerWidth && box.height <= innerHeight, lang + ' big fits: ' + s1 + ' | ' + txt($('.anvil-role-pn-big-reg')));
      btn('To a friend').click(); await sleep(400); ok(txt($('.pn-big-text')) !== s1, lang + ' big to a friend: ' + txt($('.pn-big-text')) + ' | ' + txt($('.anvil-role-pn-big-reg')));
      btn('Turn').click(); btn('Face them').click(); await sleep(300); ok(!!$('.pn-big.turned.flipped'), lang + ' turned and facing');
      // speeds
      await go('#sounds', () => $$('.pn-sound').length > 2);
      window.PP.lastClip = null; const got = [];
      for (const b of Array.from($$('.pn-sound')[1].querySelectorAll('.pn-speeds button'))) { b.click(); const c = await heard(txt(b)); got.push(c && c.from); await sleep(300); }
      ok(got.every((g) => g), lang + ' three speeds from: ' + got.join(','));
      const f = $('.pn-try input'); type(f, { fr: 'Je ne sais pas, il y a un petit problème', es: 'Está cansado para todo', it: 'Questa sera non lo so' }[lang]); btn(/disappears/).click(); await sleep(400);
      ok(txt($('.anvil-role-pn-try-out')).length > 5, lang + ' own sentence: ' + txt($('.anvil-role-pn-try-out')));
      // bingo keeps its ticks
      await go('#bingo/' + lang, () => $$('.pn-cell').length === 16);
      if (/^0 /.test(txt($('.pn-bingo-foot .anvil-role-strong')))) for (const n of [0, 1, 2, 3]) { $$('.pn-cell')[n].click(); await sleep(250); }
      const score = txt($('.pn-bingo-foot .anvil-role-strong')); await go('#sounds', () => $('.pn-sound')); await go('#bingo/' + lang, () => $$('.pn-cell').length === 16);
      ok($$('.pn-cell.on, .pn-cell.line').length === 4 && $$('.pn-cell.line').length === 4 && txt($('.pn-bingo-foot .anvil-role-strong')) === score, lang + ' bingo row kept: ' + score);
    }
    // postcard: what a stranger's link may contain
    const nasty = '<img src=x onerror="window.HACK=1"><script>window.HACK=1</' + 'script> ' + 'long '.repeat(200);
    await go('#card/it/station/' + encodeURIComponent('<b>Eve</b>'.repeat(9)) + '/' + encodeURIComponent(nasty), () => $('.pn-post'));
    ok(!window.HACK && !$('.pn-post-side img[src="x"]') && !document.querySelector('.pn-post-side b'), 'postcard shows typed code as plain text');
    ok(txt($('.anvil-role-pn-post-note')).length <= 200 && txt($('.anvil-role-pn-post-from')).length <= 40, 'postcard cut to length: ' + txt($('.anvil-role-pn-post-note')).length + ' and ' + txt($('.anvil-role-pn-post-from')).length);
    window.PP.lastClip = null; btn('Hear it').click(); ok(!!(await heard('postcard')), 'postcard plays');
    for (const bad of ['#card/fr/nonsense/x/y', '#card', '#card/zz/station', '#card/fr/station/%E0%A4%A', '#big/fr/nonsense', '#replies/nonsense', '#bingo/zz']) {
      window.UI_READY = false; location.hash = bad; await until(() => window.UI_READY, bad); await sleep(300);
      ok(!document.querySelector('.modal.in, .anvil-role-error') , bad + ' -> ' + location.hash.slice(0, 30) + ' ' + txt($('h1, .pn-big-text')).slice(0, 40));
    }
    // the trip
    await go('#trip', () => $('.pn-date') || $('.pn-count'));
    if ($('.pn-date')) {
      const d = new Date(Date.now() + 3 * 864e5), iso = d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
      const past = '2020-01-01'; $('.pn-date').value = past; btn('Start the countdown').click(); await sleep(700);
      ok(!$('.pn-count'), 'a past date is refused: ' + $$('.alert, .toast, .notification, .anvil-role-field-error').map(txt).join(' ').slice(0, 90));
      $('.pn-date').value = iso; btn('Start the countdown').click();
    }
    await until(() => $('.pn-count') && $$('.pn-row').length === 5, 'countdown');
    ok(true, 'trip: ' + txt($('.pn-count')) + ' | ' + $$('.pn-row').length + ' phrases | ' + txt($('.anvil-role-pn-tomorrow')).slice(0, 80));
    let ics = null; const made = URL.createObjectURL; URL.createObjectURL = function (b) { ics = b; return made.call(URL, b); };
    btn('Add to my calendar').click(); await until(() => ics, 'calendar file'); URL.createObjectURL = made;
    const file = await ics.text(); ok(/^BEGIN:VCALENDAR\r\n[\s\S]*END:VCALENDAR\r\n$/.test(file) && !/ATTENDEE|mailto/i.test(file) && file.split('\r\n').every((l) => new Blob([l]).size <= 75), 'calendar file: ' + (file.match(/BEGIN:VEVENT/g) || []).length + ' events, nobody invited');
    // wrong mood
    await go('#practice/1/lover', () => $('.pn-check') && $$('.anvil-role-pn-who button').length);
    let bad = 0; for (const c of $$('.anvil-role-pn-who button')) { c.click(); await sleep(250); bad += $('.pn-verdict.is-wrong') ? 1 : 0; log.push('      ' + txt(c) + ': ' + txt($('.pn-verdict')).slice(0, 150)); }
    ok(bad === 4, 'the lover line is wrong for ' + bad + ' of 5 listeners');
    // Quebec
    await go('#quebec', () => $$('.pn-qc').length > 9);
    ok(!/@|undefined|None/.test(txt($('.pn-wrap'))), 'Quebec: ' + $$('.pn-qc').length + ' expressions; ' + $$('.pn-more').map(txt).join(' '));
    // the pack
    await go('#pocket', () => btn('Save it on this device') || btn('Delete it'));
    if (btn('Save it on this device')) { btn('Save it on this device').click(); await until(() => btn('Delete it'), 'saved', 60000); }
    ok(/MB|KB/.test(txt($('.pn-pack'))), 'pack: ' + txt($('.pn-pack')));
    return { ok: !log.some((l) => /^WRONG/.test(l)), log };
  } catch (e) { return { ok: false, error: String(e && e.message || e), at: location.hash, log }; }
})();
