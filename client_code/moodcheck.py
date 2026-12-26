"""Wrong mood warning: does this line suit the person in front of you, and what to say instead. Plain Python (no Anvil
imports), tested in tools/testing/test_pocket.py.

check(text, lang, mood, listener) -> {"level": "ok" | "careful" | "wrong", "why": one or two sentences}. It looks at two
things only: the "you" that shows in the sentence (langs.register) and who the mood was written for. It can't judge
the words themselves, and `ok` says so. instead(phrase, ...) picks another mood's line of the same phrase, and only
one that passes its own check.
"""
from . import langs, tones

LISTENERS = [("stranger", "A stranger", "map"), ("boss", "Your boss", "crown"), ("colleague", "A colleague", "users"),
             ("friend", "A friend", "smile"), ("partner", "Your partner", "heart")]
WHO = {"stranger": "a stranger", "boss": "your boss", "colleague": "a colleague", "friend": "a friend", "partner": "your partner"}
FIRST = {"stranger": ["Client", "Basic"], "boss": ["Boss", "Client", "Basic"], "colleague": ["Colleague", "Basic", "Client"],
         "friend": ["Basic", "Impressed", "Sad"], "partner": ["Lover", "Basic", "Sad"]}
FORMAL = ("stranger", "boss")


def _mood(mood, listener):
    """(level, reason) from who the mood is written for."""
    if mood == "Lover" and listener != "partner":
        return "wrong", "This is how you talk to somebody you love. To %s it sounds like flirting." % WHO[listener]
    if mood == "Stupid":
        if listener in FORMAL:
            return "wrong", "This one is a joke between friends. To %s it can sound as if you're making fun of them." % WHO[listener]
        if listener == "colleague":
            return "careful", "This one is a joke. Keep it for a colleague you already laugh with."
    if mood in ("Agressive", "Frustrated"):
        return "careful", "This line answers somebody who is upset. Said to someone calm, it can start the argument it's meant to stop."
    if mood == "Sad" and listener in ("stranger", "boss", "colleague"):
        return "careful", "This line says you can see they're down. That's personal: only if you know them well enough."
    if mood in ("Client", "Boss") and listener in ("friend", "partner"):
        return "careful", "This is your work voice. To %s it can sound cold, as if something were wrong." % WHO[listener]
    return "ok", ""


def _register(reg, lang, listener):
    L = langs.info(lang)
    formal, familiar = L["formal"], L["familiar"]
    if reg == "familiar" and listener in FORMAL:
        who = "Your boss" if listener == "boss" else "A stranger"
        return "wrong", "It says %s. %s expects %s until they offer %s." % (familiar, who, formal, familiar)
    if reg == "familiar" and listener == "colleague":
        return "careful", "It says %s. Fine in many teams, but let them use it first." % familiar
    if reg == "formal" and listener in ("friend", "partner"):
        return "wrong", "It says %s. To %s that sounds distant, even annoyed. Use %s." % (formal, WHO[listener], familiar)
    if reg == "mixed":
        return "careful", "It mixes %s and %s in one sentence. Pick one and keep it." % (familiar, formal)
    return "ok", ""


def check(text, lang, mood, listener):
    if listener not in WHO or not text:
        return {"level": "ok", "why": ""}
    found = [_register(langs.register(text, lang), lang, listener), _mood(mood, listener)]
    order = {"wrong": 0, "careful": 1, "ok": 2}
    found.sort(key=lambda f: order[f[0]])
    level = found[0][0]
    if level == "ok":
        reg = langs.register(text, lang)
        why = ("%s is right for %s." % (langs.info(lang)["formal" if reg == "formal" else "familiar"].capitalize(), WHO[listener]) if reg
               else "Nothing in it says %s or %s, so it works for %s." % (langs.info(lang)["familiar"], langs.info(lang)["formal"], WHO[listener]))
        return {"level": "ok", "why": why}
    return {"level": level, "why": " ".join(f[1] for f in found if f[0] == level)}


def instead(phrase, lang, mood, listener):
    """{"mood", "text", "en"} from the same phrase that suits this listener, or None."""
    texts = phrase.get("fr") or {}
    for m in FIRST.get(listener, []):
        t = texts.get(m) or ""
        if m != mood and t and check(t, lang, m, listener)["level"] == "ok":
            return {"mood": m, "text": t, "en": (phrase.get("en") or {}).get(m) or "", "label": tones.label(m)}
    return None


def trap(text, lang, mood):
    """The one warning worth showing without being asked (Phrase finder rows): who NOT to say this to, or ""."""
    for listener in ("boss", "stranger", "friend"):
        c = check(text, lang, mood, listener)
        if c["level"] == "wrong":
            return {"boss": "Not to your boss. ", "stranger": "Not to a stranger. ", "friend": "Not to a friend. "}[listener] + c["why"]
    return ""
