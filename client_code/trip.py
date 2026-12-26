"""Trip countdown, known travel phrases and bingo ticks: one small dict per person. Kept in this browser (so it works
with no network) and, for members, in their account too (server Travel.py joins the two; nothing learned is lost).

    get() -> {"trip": {"date", "start", "lang", "places": [...]} or None, "known": {"fr": ["station", ...]},
              "bingo": {"fr": ["3", ...], "qc": [...]}, "at": when the trip was last changed (ms)}
plan(trip, day) gives the five phrases of a day; every date is the learner's own local date. ics() is a calendar file:
the app itself sends nothing to anyone.
"""
import anvil.js
import anvil.server
from anvil.js import window

from . import plan as P
from . import pocket_data as D
from . import state

KEY = "travel"
_t: dict = {"data": None, "synced": ""}


def get():
    if _t["data"] is None:
        _t["data"] = P.clean(state.store_json(KEY, {}))
    me = state.me()
    if me and not state.offline() and _t["synced"] != me.get("id"):
        r = None
        try:
            r = anvil.server.call_s("sync_travel", _t["data"])
        except Exception as e:
            print("sync_travel failed: %r" % (e,))  # this browser's copy is used, and joined next time
        if r and r.get("ok"):
            _t["synced"] = me.get("id")
            _t["data"] = P.clean(r["travel"])
            state.store_json_set(KEY, _t["data"])
    return _t["data"]


def reset(forget=False):
    """After signing in or out. forget=True also clears this browser's copy (the account keeps its own)."""
    _t["data"], _t["synced"] = None, ""
    if forget:
        state.store_json_set(KEY, None)


def _save():
    """True when it is also in the account (or nobody is signed in), False when only this browser has it."""
    state.store_json_set(KEY, _t["data"])
    if not state.me():
        return True
    if state.offline():
        return False
    try:
        r = anvil.server.call_s("save_travel", _t["data"])
        return bool(r and r.get("ok"))
    except Exception as e:
        print("save_travel failed: %r" % (e,))
        _t["synced"] = ""
        return False


def today():
    d = anvil.js.new(window.Date)
    return "%04d-%02d-%02d" % (d.getFullYear(), d.getMonth() + 1, d.getDate())


def set_trip(date, lang, places):
    d = get()
    d["trip"] = {"date": date, "start": today(), "lang": lang, "places": list(places)}
    d["at"] = int(window.Date.now())
    return _save()


def end_trip():
    d = get()
    d["trip"] = None
    d["at"] = int(window.Date.now())
    return _save()


def known(lang):
    return get()["known"].get(lang) or []


def set_known(lang, tid, on):
    k = get()["known"].setdefault(lang, [])
    if on and tid not in k:
        k.append(tid)
    if not on and tid in k:
        k.remove(tid)
    return _save()


def ticks(card):
    return get()["bingo"].get(card) or []


def set_ticks(card, values):
    get()["bingo"][card] = list(values)
    return _save()


def ics():
    return P.ics(get()["trip"], today())


def phrases_of(ids):
    return [p for p in [D.by_id(i) for i in ids] if p]
