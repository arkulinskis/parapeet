"""The trip's five phrases a day and its calendar file. Plain Python (no Anvil imports): the browser and the server
share it, and tools/testing/test_pocket.py tests it."""
from . import langs
from . import pocket_data as D

PER_DAY = 5
CARDS = ["fr", "es", "it", "qc"]


def day_no(iso):
    """Days since 0000-03-01 for 'YYYY-MM-DD' (Hinnant), or None when it isn't a real date."""
    try:
        y, m, d = [int(x) for x in str(iso).split("-")]
        if not (2000 <= y <= 2100 and 1 <= m <= 12 and 1 <= d <= 31):
            return None
    except Exception:
        return None
    yy = y - (1 if m <= 2 else 0)
    n = 365 * yy + yy // 4 - yy // 100 + yy // 400 + (153 * (m + (-3 if m > 2 else 9)) + 2) // 5 + d - 1
    return n if date_of(n) == "%04d-%02d-%02d" % (y, m, d) else None


def date_of(n):
    era = n // 146097
    doe = n - era * 146097
    yoe = (doe - doe // 1460 + doe // 36524 - doe // 146096) // 365
    doy = doe - (365 * yoe + yoe // 4 - yoe // 100)
    mp = (5 * doy + 2) // 153
    d, m = doy - (153 * mp + 2) // 5 + 1, mp + (3 if mp < 10 else -9)
    return "%04d-%02d-%02d" % (yoe + era * 400 + (1 if m <= 2 else 0), m, d)


def clean(raw):
    """A safe copy of whatever a browser or the database holds."""
    raw = raw if isinstance(raw, dict) else {}
    ids = set(p["id"] for p in D.TRAVEL)
    places = [k for k, _, _ in D.PLACES]
    trip, t = None, raw.get("trip")
    if isinstance(t, dict) and day_no(t.get("date")) is not None and t.get("lang") in langs.CODES:
        start = t.get("start") if day_no(t.get("start")) is not None else t["date"]
        picked = [p for p in places if p in (t.get("places") or [])] or places
        trip = {"date": str(t["date"]), "start": str(start), "lang": t["lang"], "places": picked}
    known, bingo = raw.get("known") or {}, raw.get("bingo") or {}
    out = {"trip": trip, "known": {}, "bingo": {}, "at": 0}
    if isinstance(known, dict):
        for c in langs.CODES:
            out["known"][c] = [i for i in _once(known.get(c)) if i in ids]
    if isinstance(bingo, dict):
        for c in CARDS:
            out["bingo"][c] = [i for i in _once(bingo.get(c)) if i.isdigit() and int(i) < 16]
    try:
        out["at"] = max(0, int(raw.get("at") or 0))
    except Exception:
        pass
    return out


def _once(values):
    out: list = []
    for v in (values if isinstance(values, (list, tuple)) else []):
        s = str(v)
        if s not in out:
            out.append(s)
    return out[:200]


def join(a, b):
    """Two copies (account, browser): everything known or ticked in either, and the trip changed last."""
    a, b = clean(a), clean(b)
    out = clean(b if b["at"] > a["at"] else a)
    for part in ("known", "bingo"):
        for k in set(list(a[part]) + list(b[part])):
            out[part][k] = _once((a[part].get(k) or []) + (b[part].get(k) or []))
    return out


def order(places):
    """The phrases of these places, one place after the other in turn, so a short trip still touches them all.
    Health and emergencies are always in, near the front."""
    rows = [[p["id"] for p in D.TRAVEL if p["place"] == k] for k, _, _ in D.PLACES if k in places or k == "health"]
    out: list = []
    for n in range(max([len(r) for r in rows] or [0])):
        for r in rows:
            if n < len(r):
                out.append(r[n])
    return out


def days_left(trip, today):
    a, b = day_no(trip["date"]), day_no(today)
    return (a or 0) - (b or 0)


def for_day(trip, today):
    """{"ids": [5 ids], "day": 1.., "review": True once every phrase had its day}."""
    ids = order(trip["places"])
    n = max(0, (day_no(today) or 0) - (day_no(trip["start"]) or 0))
    out = [ids[(n * PER_DAY + i) % len(ids)] for i in range(min(PER_DAY, len(ids)))]
    return {"ids": out, "day": n + 1, "review": n * PER_DAY >= len(ids)}


def _fold(line):
    """iCalendar lines are at most 75 bytes; a longer one goes on after a line break and a space."""
    out, cur, size = [], "", 0
    for ch in line:
        w = len(ch.encode("utf-8"))
        if size + w > 73:
            out.append(cur)
            cur, size = " ", 1
        cur += ch
        size += w
    return "\r\n".join(out + [cur])


def _esc(s):
    return s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def ics(trip, today):
    """A calendar file: 15 minutes at 8:00 every day until the trip (at most 60 days), with the day's five phrases.
    Times have no zone on purpose: 8:00 wherever the phone is."""
    lang, first = trip["lang"], day_no(today) or 0
    last = min(day_no(trip["date"]) or first, first + 59)
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Parapeet//Trip countdown//EN", "CALSCALE:GREGORIAN"]
    for n in range(first, last + 1):
        day = date_of(n)
        body = "\n".join("%s = %s" % (D.text(p, lang), p["en"]) for p in [D.by_id(i) for i in for_day(trip, day)["ids"]] if p)
        stamp = day.replace("-", "")
        lines += ["BEGIN:VEVENT", "UID:parapeet-%s-%s@parapeet.com" % (lang, stamp), "DTSTAMP:%sT000000Z" % today.replace("-", ""),
                  "DTSTART:%sT080000" % stamp, "DTEND:%sT081500" % stamp,
                  "SUMMARY:" + _esc("Five %s phrases (%s)" % (langs.name(lang), "travel day" if n == day_no(trip["date"]) else "%d days to go" % (day_no(trip["date"]) - n) if day_no(trip["date"]) - n != 1 else "1 day to go")),
                  "DESCRIPTION:" + _esc(body + "\n\nhttps://parapeet.com/#trip"), "URL:https://parapeet.com/#trip", "TRANSP:TRANSPARENT", "END:VEVENT"]
    lines.append("END:VCALENDAR")
    return "\r\n".join(_fold(l) for l in lines) + "\r\n"
