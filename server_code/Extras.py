"""More reply sets ("What they answer back") and Québec phrases, uploaded as a CSV file on Admin -> Phrases, and the
offline copy of the whole library. The free starter sets ship with the app (client_code/pocket_data.py, quebec.py);
rows here have Access "free" (everyone) or "paid" (the one-time unlock: Lifetime.unlocked, checked here).

CSV columns: Kind (reply / quebec), Key, Lang, LineID, Mood, Access, Text, Word, English, Note, Standard, Register, Source.
  reply    three rows or more per set, same LineID + Mood (or Key = a travel phrase id): Text = the answer, Word = the
           word to catch, which must be in the Text, English = its meaning.
  quebec   one row per phrase: Key = its id, Text, Standard (what a textbook says), English, Note, Register (anyone /
           relaxed / hear), Mood, Source (the page it was checked on).
Uploading a set again replaces it. Nothing in the phrase tables is touched.
"""
import re
import unicodedata

import anvil.server
from anvil.tables import app_tables

from . import common as C
from . import Lifetime, Phrases, langs, quebec, tones
from . import pocket_data as D

VOICE_BATCH = 8


def table():
    try:
        return app_tables.phrase_extras
    except AttributeError:
        return None


def words(text):
    s = unicodedata.normalize("NFD", (text or "").lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return [w for w in re.split(r"[^a-z0-9]+", s) if w]


def has_word(text, word):
    """Every word of `word` stands in `text`, in a row."""
    t, w = words(text), words(word)
    return bool(w) and any(t[i:i + len(w)] == w for i in range(len(t) - len(w) + 1))


@anvil.server.callable
def get_extras(lang="fr"):
    """{"replies": {key: [[answer, word, English]]}, "quebec": [...], "locked": {"replies": n, "quebec": n}}. Paid rows
    only as a count until the unlock; a set for a library phrase this person can't open is left out."""
    lang = langs.valid(lang)
    out = {"replies": {}, "quebec": [], "locked": {"replies": 0, "quebec": 0}}
    t = table()
    if t is None:
        return out
    user = C.me()
    paid = Lifetime.unlocked(user)
    open_ids = None
    for r in t.search(Lang=lang):
        kind = "replies" if r["Kind"] == "reply" else "quebec"
        care = bool(r["Kind"] == "reply" and (D.by_id(r["Key"]) or {}).get("care"))
        if r["Access"] != "free" and not paid and not care:
            out["locked"][kind] += 1
            continue
        if kind == "quebec":
            out["quebec"].append(r["Data"])
            continue
        if r["LineID"] is not None:
            if open_ids is None:
                open_ids = set(p["id"] for p in Phrases.get_phrases(lang)["phrases"])
            if int(r["LineID"]) not in open_ids:
                continue
        out["replies"][r["Key"]] = r["Data"]["answers"]
    out["quebec"].sort(key=lambda q: q["id"])
    return out


def _voices(lang, ids):
    t = Phrases.voice_table(lang)
    if t is None:
        return []
    out = []
    for r in t.search():
        n = str(r["LineID"] or "").strip()
        if n.isdigit() and int(n) in ids and r["Type"] in tones.KEYS and r["VoiceFile"] is not None:
            out.append("%s-%s" % (n, r["Type"]))
    return sorted(set(out))


@anvil.server.callable(require_user=True)
def offline_library(lang="fr"):
    """The full pocket pack: every phrase this account can open, for the device, and which ones have a recording."""
    user = C.require_user()
    if not Lifetime.unlocked(user):
        return C.fail("locked")
    lang = langs.valid(lang)
    found = Phrases.get_phrases(lang)["phrases"]
    return C.ok(phrases=found, voices=_voices(lang, set(p["id"] for p in found)))


@anvil.server.callable(require_user=True)
def offline_voices(lang, refs):
    """Up to 8 recordings as base64 text: {"p:12-Boss": "..."}."""
    import base64
    user = C.require_user()
    if not Lifetime.unlocked(user):
        return {}
    lang = langs.valid(lang)
    ids = set(p["id"] for p in Phrases.get_phrases(lang)["phrases"])
    t, out = Phrases.voice_table(lang), {}
    for ref in list(refs or [])[:VOICE_BATCH]:
        n, dash, mood = str(ref).partition("-")
        if t is None or not n.isdigit() or int(n) not in ids or mood not in tones.KEYS:
            continue
        for r in t.search(LineID=n, Type=mood):
            if r["VoiceFile"] is not None:
                out["p:%s-%s" % (n, mood)] = base64.b64encode(r["VoiceFile"].get_bytes()).decode("ascii")
            break
    return out


# ---- the upload (Admin -> Phrases; PhraseFiles.admin_upload_phrases sends files with a Kind column here)
def upload(rows):
    t = table()
    if t is None:
        return C.fail("The phrase_extras table doesn't exist yet: accept the Schema Mismatch in the Anvil editor first.")
    problems, sets, order = [], {}, []
    for n, raw in enumerate(rows, start=2):
        row = dict(((k or "").strip(), (v or "").strip() if isinstance(v, str) else "") for k, v in raw.items())
        kind, lang = row.get("Kind", "").lower(), row.get("Lang", "").lower()
        if not kind and not row.get("Text"):
            continue
        if kind not in ("reply", "quebec") or lang not in langs.CODES or (kind == "quebec" and lang != "fr"):
            problems.append("Line %d: Kind must be reply or quebec, and Lang fr, es or it (quebec: fr)." % n)
            continue
        access = row.get("Access", "").lower() or "paid"
        if access not in ("free", "paid"):
            problems.append("Line %d: Access must be free or paid." % n)
            continue
        text, en = C.text(row.get("Text"), 300), C.text(row.get("English"), 300)
        mood = row.get("Mood") or "Basic"
        if not text or not en or mood not in tones.KEYS:
            problems.append("Line %d: Text, English and a known Mood are needed." % n)
            continue
        if kind == "quebec":
            key, reg = C.text(row.get("Key"), 30).lower(), row.get("Register", "").lower()
            if not re.match(r"^[a-z0-9]+$", key) or reg not in quebec.REG or not row.get("Standard") or quebec.by_id(key):
                problems.append("Line %d: a Québec phrase needs a new Key (letters and digits), Standard, and Register anyone, relaxed or hear." % n)
                continue
            src = C.text(row.get("Source"), 300)
            data = {"id": key, "mood": mood, "text": text, "std": C.text(row["Standard"], 300), "en": en, "reg": reg,
                    "note": C.text(row.get("Note"), 500), "src": src if src.startswith("https://") else ""}
            sets[(kind, key, lang)] = {"LineID": None, "Mood": mood, "Access": access, "Data": data}
            order.append((kind, key, lang))
            continue
        line, word = row.get("LineID", ""), C.text(row.get("Word"), 60)
        if line and line.isdigit():
            key = "%d-%s" % (int(line), mood)
        elif D.by_id(row.get("Key", "")):
            key, line = row["Key"], ""
        else:
            problems.append("Line %d: a reply needs a LineID, or a travel phrase's Key." % n)
            continue
        if not has_word(text, word):
            problems.append("Line %d: the word to catch (%s) isn't in the answer." % (n, word or "empty"))
            continue
        k = (kind, key, lang)
        if k not in sets:
            sets[k] = {"LineID": int(line) if line else None, "Mood": mood, "Access": access, "Data": {"answers": []}}
            order.append(k)
        sets[k]["Data"]["answers"].append([text, word, en])
    added = updated = 0
    by_lang: dict = {}
    for k in order:
        kind, key, lang = k
        s = sets[k]
        if kind == "reply" and len(s["Data"]["answers"]) < 3:
            problems.append("%s (%s): a set needs three answers." % (key, lang))
            continue
        row = t.get(Kind=kind, Key=key, Lang=lang)
        if row is None:
            t.add_row(Kind=kind, Key=key, Lang=lang, **s)
            added += 1
        else:
            row.update(**s)
            updated += 1
        by_lang[lang] = by_lang.get(lang, 0) + 1
    if not (added or updated):
        return {"ok": False, "error": problems[0] if problems else "The file has no sets.", "problems": problems[:20]}
    return C.ok(added=added, updated=updated, skipped=0, problems=problems[:20], by_lang=by_lang, extras=True)


def counts():
    """For Admin -> Phrases."""
    t = table()
    if t is None:
        return {"ready": False, "reply": 0, "quebec": 0, "paid": 0}
    out = {"ready": True, "reply": 0, "quebec": 0, "paid": 0}
    for r in t.search():
        if r["Kind"] in ("reply", "quebec"):
            out[r["Kind"]] += 1
        if r["Access"] != "free":
            out["paid"] += 1
    return out
