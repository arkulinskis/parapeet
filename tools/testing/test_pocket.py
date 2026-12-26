"""Tests for the travel content and rules (client_code: pocket_data, quebec, street, plan, moodcheck), no Anvil needed.

    python tools/testing/test_pocket.py      -> ALL OK, or the first failure
"""
import datetime as dt
import importlib
import json
import pathlib
import re
import shutil
import sys
import tempfile
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parents[2]
tmp = pathlib.Path(tempfile.mkdtemp())
(tmp / "cc").mkdir()
for f in ("langs", "tones", "pocket_data", "quebec", "street", "plan", "moodcheck"):
    shutil.copyfile(ROOT / "client_code" / (f + ".py"), tmp / "cc" / (f + ".py"))
(tmp / "cc" / "__init__.py").write_text("")
sys.path[:0] = [str(tmp), str(ROOT / "server_code")]
langs, tones, D, Q, S, P, M = [importlib.import_module("cc." + n) for n in ("langs", "tones", "pocket_data", "quebec", "street", "plan", "moodcheck")]
import sample_phrases  # noqa: E402


def words(s):
    s = unicodedata.normalize("NFD", s.lower())
    return [w for w in re.split(r"[^a-z0-9]+", "".join(c for c in s if not unicodedata.combining(c))) if w]


def inside(text, word):
    t, w = words(text), words(word)
    return bool(w) and any(t[i:i + len(w)] == w for i in range(len(t)))


# the phrases
assert len(D.TRAVEL) >= 40 and len(set(p["id"] for p in D.TRAVEL)) == len(D.TRAVEL)
for p in D.TRAVEL:
    assert p["place"] in [k for k, _, _ in D.PLACES] and p["care"] == (p["place"] == "health" or p["id"] == "allergy"), p["id"]
    for c in langs.CODES:
        formal, friend = p[c]
        assert formal and langs.register(formal, c) not in ("familiar", "mixed"), (p["id"], c, formal, langs.register(formal, c))
        assert langs.register(friend, c) != "formal", (p["id"], c, friend)
sample = dict((p["id"], p) for p in sample_phrases.PHRASES)
for key, sets in D.REPLIES.items():
    assert D.by_id(key) or int(key.split("-")[0]) in sample, key
    for c in langs.CODES:
        assert len(sets[c]) == 3 and len(set(r[1] for r in sets[c])) == 3, (key, c)
        for text, word, en in sets[c]:
            assert inside(text, word) and en, (key, c, text, word)
for c in langs.CODES:
    assert len(D.HEARD[c]) == 16
    pack = {}
    for g in [k for k, _, _ in D.PLACES] + ["office", "sounds"]:
        pack[g] = json.loads((ROOT / "theme" / "assets" / ("pv-%s-%s.json" % (c, g))).read_text())
    for p in D.TRAVEL:
        assert p["id"] in pack[p["place"]] and (not p[c][1] or p["id"] + "~" in pack[p["place"]]), ("no voice", c, p["id"])
    for key in D.REPLIES:
        g = (D.by_id(key) or {}).get("place", "office")
        assert all("r:%s:%d" % (key, n) in pack[g] for n in range(3)), ("no voice", c, key)
    for s in S.SOUNDS[c]:
        assert all("s:%s:%s" % (s["id"], v) in pack["sounds"] for v in ("slow", "normal", "street")), ("no voice", c, s["id"])
assert S.written("Je ne sais pas.", "fr") and S.written("", "fr") == [] and S.written("Bonjour", "fr") == []
for q in Q.FREE:
    assert q["mood"] in tones.KEYS and q["reg"] in Q.REG and q["src"].startswith("https://") and q["note"] and q["std"], q["id"]

# the plan
for iso in ("2024-02-29", "2026-12-31", "2027-01-01", "2028-03-01"):
    assert P.date_of(P.day_no(iso)) == iso and P.day_no(iso) - P.day_no("2026-01-01") == (dt.date.fromisoformat(iso) - dt.date(2026, 1, 1)).days
assert P.day_no("2026-02-30") is None and P.day_no("x") is None and P.day_no(None) is None
trip = P.clean({"trip": {"date": "2027-01-09", "start": "2026-12-26", "lang": "fr", "places": ["cafe", "transit"]}})["trip"]
assert P.days_left(trip, "2026-12-26") == 14
ids = P.order(trip["places"])
assert set(D.by_id(i)["place"] for i in ids) == {"cafe", "transit", "health"} and len(set(ids)) == len(ids)
seen = []
for n in range(14):
    d = P.for_day(trip, P.date_of(P.day_no("2026-12-26") + n))
    assert len(d["ids"]) == 5 and d["review"] == (len(seen) >= len(ids)), (n, d)
    seen += d["ids"]
assert set(seen) == set(ids), "every phrase has its day in a two-week countdown"
text = P.ics(trip, "2026-12-26")
assert text.count("BEGIN:VEVENT") == 15 and "DTSTART:20261226T080000\r\n" in text and "DTSTART:20270109T080000\r\n" in text and "\n\n" not in text
assert all(len(l.encode("utf-8")) <= 75 for l in text.split("\r\n")) and "VALARM" not in text and "ATTENDEE" not in text
assert P.clean("rubbish") == P.clean({}) and P.clean({"trip": {"date": "2027-13-01", "lang": "fr"}})["trip"] is None
a, b = {"known": {"fr": ["wifi"]}, "at": 1}, {"known": {"fr": ["station"]}, "at": 2, "trip": {"date": "2027-01-09", "lang": "es"}}
assert sorted(P.join(a, b)["known"]["fr"]) == ["station", "wifi"] and P.join(a, b)["trip"]["lang"] == "es" and P.join(b, a)["trip"]["lang"] == "es"

# the wrong mood warning
c = lambda t, m, w, l="fr": M.check(t, l, m, w)["level"]  # noqa: E731
assert c("Tu peux répéter ?", "Basic", "boss") == "wrong" and c("Tu peux répéter ?", "Basic", "friend") == "ok"
assert c("Vous pouvez répéter ?", "Basic", "friend") == "wrong" and c("Vous pouvez répéter ?", "Basic", "stranger") == "ok"
assert c("Mon amour, un café ?", "Lover", "boss") == "wrong" and c("Mon amour, un café ?", "Lover", "partner") == "ok"
assert c("¿Puede ayudarme usted?", "Client", "partner", "es") == "wrong" and c("Come posso aiutarLa?", "Client", "stranger", "it") == "ok"
for p in sample_phrases.PHRASES:
    for l in langs.CODES:
        phrase = {"fr": dict(zip(tones.KEYS, p[l])), "en": dict(zip(tones.KEYS, p["en"]))}
        for m in tones.KEYS:
            for w, _, _ in M.LISTENERS:
                r = M.check(phrase["fr"][m], l, m, w)
                assert r["level"] in ("ok", "careful", "wrong") and r["why"], (p["id"], l, m, w)
                i = M.instead(phrase, l, m, w)
                assert i is None or M.check(i["text"], l, i["mood"], w)["level"] == "ok"
print("ALL OK (%d travel phrases, %d reply sets, %d Québec phrases)" % (len(D.TRAVEL), len(D.REPLIES), len(Q.FREE)))
