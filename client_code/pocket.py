"""One way to name, find and hear any phrase of the travel pages, with or without a network.

A ref: "station" (travel phrase, to a stranger), "station~" (to a friend), "12-Boss" (a library phrase in a mood),
"qc.allo" (Québec). item(ref, lang) -> {ref, text, en, reg, mood, group, clip, care, voice} or None.
speak(item, done): the app's own recording if there is one, else the browser's voice. done(result, how) with how =
"clip", "file" or "device".
extras(lang): the reply sets and Québec phrases uploaded on Admin -> Phrases (server Extras.py), on top of the ones
that ship with the app.
"""
import json

import anvil.server

from . import langs, phrases, pp, quebec, state, tones
from . import pocket_data as D

_x: dict = {}
QC_VOICE = "fr-CA"


def parse(ref):
    """("travel", id, friend) | ("library", LineID, mood) | ("qc", id, "") | None"""
    s = str(ref or "")[:40]
    if s.startswith("qc."):
        return "qc", s[3:], ""
    if "-" in s:
        n, m = s.split("-", 1)
        mood = tones.key_for_label(m)
        return ("library", int(n), mood) if n.isdigit() and mood else None
    friend = s.endswith("~")
    return ("travel", s.rstrip("~"), friend) if D.by_id(s.rstrip("~")) else None


def from_travel(p, lang, friend=False):
    use = bool(friend and p[lang][1])
    text = D.text(p, lang, friend)
    return {"ref": p["id"] + ("~" if use else ""), "text": text, "en": p["en"], "lang": lang, "mood": "Basic", "group": p["place"],
            "clip": p["id"] + ("~" if use else ""), "care": p["care"], "voice": "fr", "phrase": None,
            "reg": langs.register(text, lang) or ("familiar" if use else ("formal" if p[lang][1] else ""))}


def from_library(p, mood, lang):
    text = (p["fr"].get(mood) or "")
    return {"ref": "%d-%s" % (p["id"], mood), "text": text, "en": (p["en"].get(mood) or p["en"].get("Basic") or ""), "lang": lang,
            "mood": mood, "group": "library", "clip": "p:%d-%s" % (p["id"], mood), "care": False, "voice": "fr", "phrase": p,
            "reg": langs.register(text, lang)}


def from_quebec(q):
    return {"ref": "qc." + q["id"], "text": q["text"], "en": q["en"], "lang": "fr", "mood": q["mood"], "group": "", "clip": "",
            "care": False, "voice": QC_VOICE, "phrase": None, "reg": langs.register(q["text"], "fr")}


def item(ref, lang):
    k = parse(ref)
    if k is None:
        return None
    if k[0] == "travel":
        return from_travel(D.by_id(k[1]), lang, k[2])
    if k[0] == "qc":
        q = quebec.by_id(k[1], quebec_items())
        return from_quebec(q) if q else None
    if lang == state.lang() and not state.offline():
        p = phrases.find(k[1])
        if p is not None and p["fr"].get(k[2]):
            return from_library(p, k[2], lang)
    if state.offline():
        for p in library_offline(lang):
            if p["id"] == k[1] and p["fr"].get(k[2]):
                return from_library(p, k[2], lang)
        return None
    found = anvil.server.call("duel_cards", lang, [[k[1], k[2]]])
    if not found:
        return None
    c = found[0]
    return from_library({"id": c["id"], "fr": {k[2]: c["text"], "Basic": c["neutral"]}, "en": {k[2]: c["en"]}}, k[2], lang)


# ---- sound
def speak(it, done=None, speed=None):
    def finish(result, how):
        if done:
            done(result, how)

    def device(result=None):
        tag = it["voice"] if it["voice"] != "fr" else langs.info(it["lang"])["tts"]
        pp.fire("say", [it["text"], tag, it["mood"]] + ([speed] if speed else []), lambda r: finish(r, "device"))

    def after_file(result):
        if result in ("ok", "silent", "stopped"):
            finish(result, "file")
        else:
            office()

    def office():
        clip(it["lang"], "office" if it["group"] == "library" else it["group"], it["clip"],
             lambda r: finish(r, "clip") if r in ("ok", "silent", "stopped") else device(), speed)

    if it["voice"] != "fr" or not it["clip"]:
        device()
    elif it["group"] == "library":
        k = parse(it["ref"])
        if state.offline():
            clip(it["lang"], "library", it["clip"], lambda r: finish(r, "file") if r in ("ok", "silent", "stopped") else office(), speed)
            return
        url = phrases.voice_url(k[1], k[2], "fr") if it["lang"] == state.lang() else None
        if url:
            pp.fire("play", [url, 1] + ([speed] if speed else []), after_file)
        else:
            office()
    else:
        office()


def clip(lang, group, cid, done=None, speed=None):
    """One recording: done("ok" | "none" | "error")."""
    pp.fire("clip", [lang, group, cid, speed], done)


def reply_group(key):
    p = D.by_id(key)
    return p["place"] if p else "office"


# ---- more sets, uploaded by the admin
def _empty():
    return {"replies": {}, "quebec": [], "locked": {"replies": 0, "quebec": 0}}


def extras(lang):
    if lang in _x:
        return _x[lang]
    if state.offline():
        d = saved(lang) or {}
        _x[lang] = dict(_empty(), **{k: d[k] for k in ("replies", "quebec") if d.get(k)})
        return _x[lang]
    try:
        _x[lang] = anvil.server.call_s("get_extras", lang)
    except Exception as e:
        print("get_extras failed: %r" % (e,))
        return _empty()  # not kept: asked again next time
    return _x[lang]


def reset():
    _x.clear()


def quebec_items():
    return list(quebec.FREE) + list(extras("fr")["quebec"])


def reply_sets(lang):
    """[key] of every set that can be used now: the app's own, then the uploaded ones."""
    more = extras(lang)["replies"]
    return D.sets() + [k for k in more if k not in D.REPLIES]


def replies(key, lang):
    """[[answer, key word, English], ...] or []."""
    key = str(key).rstrip("~")
    own = D.REPLIES.get(key)
    return list(own[lang]) if own else list(extras(lang)["replies"].get(key) or [])


# ---- the saved pack
def saved(lang):
    raw = pp.PP.packRead(lang)
    try:
        return json.loads(raw) if raw else None
    except Exception:
        return None


def library_offline(lang):
    return (saved(lang) or {}).get("library") or []


def packs():
    return dict((p.lang, {"saved": p.saved, "bytes": int(p.bytes), "clips": int(p.clips)}) for p in pp.PP.packList())


def save_pack(lang, full=False, tell=None):
    """Free: the 48 travel phrases, their answers and the slow / normal / street clips, with sound. full=True (one-time
    unlock, checked on the server) adds the whole library with its recorded voices. {"ok", "error", ...}"""
    import random, re, datetime, time  # noqa: Anvil fetches these the first time they're needed: do it now, not on the plane
    groups = [k for k, _, _ in D.PLACES] + ["office", "sounds"]
    more = extras(lang)
    data = {"replies": more["replies"], "quebec": more["quebec"] if lang == "fr" else []}
    clips: dict = {}
    if full:
        r = anvil.server.call("offline_library", lang)
        if not r.get("ok"):
            return {"ok": False, "error": r.get("error") or "locked"}
        data["library"] = r["phrases"]
        todo = r["voices"]
        for n in range(0, len(todo), 8):
            if tell:
                tell("Voices: %d of %d" % (n, len(todo)))
            clips.update(anvil.server.call_s("offline_voices", lang, todo[n:n + 8]))
    r = pp.PP.packSave(lang, groups, json.dumps(data), json.dumps(clips) if clips else None)
    if r.ok:
        return {"ok": True, "bytes": int(r.bytes), "clips": int(r.clips), "saved": r.saved, "error": ""}
    return {"ok": False, "error": r.error}


def size_text(n):
    return "%.1f MB" % (n / 1048576.0) if n >= 104858 else "%d KB" % max(1, n // 1024)
