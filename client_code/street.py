"""Slow, normal, street: what fast speech does to a sentence. Plain Python (no Anvil imports).

SOUNDS   sentences with three recordings each (slow, normal, street): the careful spelling, how the street version would
         be written, its sounds in IPA, and which sounds go. `say` is what the voice tool reads for the street version
         (tools/voices.py feeds it these sounds, so the reduction is really spoken).
written() the same changes found in ANY sentence by a few safe rules. Those are shown in writing only: there is no
         recording of them, and the page says so.

Sources (read 2026-12-26):
  French   https://elon.io/grammar/french/pronunciation/sound-changes-in-fast-speech and, for "je ne sais pas" as a
           reduced chunk, https://aclweb.org/anthology/2016.jeptalnrecital-jep.28.pdf
  Spanish  para to pa: https://scholarworks.iu.edu/dspace/items/3ff07067-682d-4acf-9d43-21454b4ba032
           -ado losing its d: https://scholarworks.iu.edu/journals/index.php/iulcwp/article/download/26207/31831/61891
           two equal vowels becoming one: https://ddd.uab.cat/pub/caplli/2017/300087e5206e/2017_Aguilar_EnlacesPostl_xicos.pdf
  Italian  questo to 'sto: https://www.treccani.it/enciclopedia/aferesi_(Enciclopedia-dell'Italiano)/
"""
import re

SOURCES = {
    "fr": [("Sound changes in fast French", "https://elon.io/grammar/french/pronunciation/sound-changes-in-fast-speech"),
           ("Reduced word sequences in spontaneous French (JEP 2016)", "https://aclweb.org/anthology/2016.jeptalnrecital-jep.28.pdf")],
    "es": [("Pa and para in spoken Spanish", "https://scholarworks.iu.edu/dspace/items/3ff07067-682d-4acf-9d43-21454b4ba032"),
           ("When the d of -ado goes", "https://scholarworks.iu.edu/journals/index.php/iulcwp/article/download/26207/31831/61891")],
    "it": [("Aferesi, Enciclopedia dell'Italiano (Treccani)", "https://www.treccani.it/enciclopedia/aferesi_(Enciclopedia-dell'Italiano)/")],
}

SOUNDS: dict = {
    "fr": [
        {"id": "sais", "full": "Je ne sais pas.", "street": "Chais pas.", "ipa": "ʃe pa", "say": "ʃe pˈa.", "en": "I don't know.",
         "drops": [["ne", "gone: everyday speech drops it"], ["je + s", "je loses its vowel, and j + s melt into one ch sound"]]},
        {"id": "suis", "full": "Je suis en retard.", "street": "Chuis en r'tard.", "ipa": "ʃɥi ɑ̃ ʁtaʁ", "say": "ʃɥi ɑ̃ ʁtˈaʁ.", "en": "I'm late.",
         "drops": [["je + s", "melt into ch: chuis"], ["e of retard", "the weak e disappears"]]},
        {"id": "asvu", "full": "Tu as vu ça ?", "street": "T'as vu ça ?", "ipa": "ta vy sa", "say": "ta vy sˈa?", "en": "Did you see that?",
         "drops": [["u of tu", "gone before a vowel: t'as, t'es"]]},
        {"id": "ouest", "full": "Tu es où maintenant ?", "street": "T'es où maint'nant ?", "ipa": "te u mɛ̃tnɑ̃", "say": "te u mɛ̃tnˈɑ̃?", "en": "Where are you now?",
         "drops": [["u of tu", "gone before a vowel"]]},
        {"id": "ilya", "full": "Il y a un problème.", "street": "Y a un problème.", "ipa": "ja œ̃ pʁɔblɛm", "say": "ja œ̃ pʁɔblˈɛm.", "en": "There's a problem.",
         "drops": [["il", "gone: il y a becomes ya"]]},
        {"id": "faut", "full": "Il ne faut pas.", "street": "Faut pas.", "ipa": "fo pa", "say": "fo pˈa.", "en": "You mustn't.",
         "drops": [["il", "gone before faut"], ["ne", "gone"]]},
        {"id": "parce", "full": "Parce que je ne veux pas.", "street": "Pasque j'veux pas.", "ipa": "paskə ʒvø pa", "say": "paskə ʒvø pˈa.", "en": "Because I don't want to.",
         "drops": [["r of parce", "gone: pasque"], ["ne", "gone"], ["e of je", "gone"]]},
        {"id": "quoi", "full": "Qu'est-ce que tu fais ?", "street": "Kess tu fais ?", "ipa": "kɛs ty fɛ", "say": "kɛs ty fˈɛ?", "en": "What are you doing?",
         "drops": [["que", "gone: qu'est-ce que shrinks to kess"]]},
        {"id": "petit", "full": "Un petit café ?", "street": "Un p'tit café ?", "ipa": "œ̃ pti kafe", "say": "œ̃ pti kafˈe?", "en": "A little coffee?",
         "drops": [["e of petit", "the weak e disappears"]]},
        {"id": "chose", "full": "Il y a quelque chose.", "street": "Y a quèque chose.", "ipa": "ja kɛkʃoz", "say": "ja kɛkʃˈoz.", "en": "There's something.",
         "drops": [["il", "gone"], ["l of quelque", "gone: quèque chose"]]},
    ],
    "es": [
        {"id": "casa", "full": "Voy para casa.", "street": "Voy pa casa.", "ipa": "boj pa kasa", "say": "bˈoj pa kˈasa.", "en": "I'm heading home.",
         "drops": [["ra of para", "gone: para shrinks to pa, half the time in one count of everyday talk"]]},
        {"id": "cansado", "full": "Estoy cansado.", "street": "Estoy cansao.", "ipa": "estoj kansao", "say": "estˈoj kansˈao.", "en": "I'm tired. (said by a man)",
         "drops": [["d of -ado", "gone: -ado becomes -ao"]]},
        {"id": "cerrado", "full": "Está todo cerrado.", "street": "Está todo cerrao.", "ipa": "esta toðo serao", "say": "estˈa tˈoðo serˈao.", "en": "Everything's closed.",
         "drops": [["d of -ado", "gone. In cerrada or perdido it holds on longer"]]},
        {"id": "aqui", "full": "La farmacia está aquí.", "street": "La farmacia est'aquí.", "ipa": "la farmasja estaki", "say": "la faɾmˈasja estakˈi.", "en": "The pharmacy is here.",
         "drops": [["one a of está aquí", "two equal vowels side by side become one"]]},
        {"id": "paraque", "full": "¿Para qué?", "street": "¿Pa qué?", "ipa": "pa ke", "say": "pa kˈe?", "en": "What for?",
         "drops": [["ra of para", "gone"]]},
    ],
    "it": [
        {"id": "treno", "full": "Questo treno è in ritardo.", "street": "'Sto treno è in ritardo.", "ipa": "sto trɛno ɛ in ritardo", "say": "sto trˈɛno ɛ in ritˈardo.", "en": "This train is late.",
         "drops": [["que of questo", "gone: 'sto. Common in relaxed speech, not for your boss"]]},
        {"id": "valigia", "full": "Questa valigia pesa.", "street": "'Sta valigia pesa.", "ipa": "sta validʒa peza", "say": "sta valˈiʤa pˈeza.", "en": "This suitcase is heavy.",
         "drops": [["que of questa", "gone: 'sta"]]},
        {"id": "rumore", "full": "Che cos'è questo rumore?", "street": "Che cos'è 'sto rumore?", "ipa": "ke kozɛ sto rumore", "say": "ke kozˈɛ sto rumˈore?", "en": "What's this noise?",
         "drops": [["que of questo", "gone: 'sto"]]},
    ],
}

NOTES = {
    "fr": "French loses the most: weak e, ne, the l of il. You should recognise these forms. Use them with friends once they come by themselves.",
    "es": "Spanish keeps its vowels and loses consonants between them. How much depends on the region: you'll hear cansao far more in Seville than in Bogotá.",
    "it": "Italian drops very little: nearly every written letter is said. Fast Italian is mostly just fast, so there are only three here.",
}

_RULES: dict = {
    "fr": [(r"\bje ne sais pas\b", "chais pas", "je ne sais pas melts into chais pas"),
           (r"\bje suis\b", "chuis", "je + s becomes ch"), (r"\bje sais\b", "chais", "je + s becomes ch"),
           (r"\bparce que\b", "pasque", "the r of parce goes"), (r"\bqu'est-ce que\b", "kess", "qu'est-ce que shrinks to kess"),
           (r"\bil y a\b", "y a", "il goes"), (r"\bil faut\b", "faut", "il goes"),
           (r"\btu (as|es|avais|étais|aimerais|auras|aurais)\b", r"t'\1", "tu loses its u before a vowel"),
           (r"\bquelque chose\b", "quèque chose", "the l goes"), (r"\bpetite?\b", "p'tit", "the weak e goes")],
    "es": [(r"\bpara\b", "pa", "para shrinks to pa"), (r"\b(\w{2,})ado\b", r"\1ao", "the d of -ado goes")],
    "it": [(r"\bquesto\b", "'sto", "questo loses its start"), (r"\bquesta\b", "'sta", "questa loses its start")],
}
# words ending in -ado that are not the everyday participle/adjective, or where the d stays in careful lists
_KEEP = {"es": {"grado", "lado", "estado", "nado", "hado", "vado", "enado"}}


def written(text, lang):
    """[(what is written, what you may hear, why)] for the reductions we can point at safely. At most 3."""
    out, seen = [], set()
    s = (text or "").replace("’", "'")
    for pattern, new, why in _RULES.get(lang, []):
        m = re.search(pattern, s, re.I)
        if not m or m.group(0).lower() in _KEEP.get(lang, set()):
            continue
        old = m.group(0)
        if any(old.lower() in o or o in old.lower() for o in seen):
            continue
        heard = re.sub(pattern, new, old, flags=re.I)
        if old.lower() == "petite":
            heard = "p'tite"
        if old[:1].isupper():
            i = 1 if heard[:1] == "'" else 0
            heard = heard[:i] + heard[i:i + 1].upper() + heard[i + 1:]
        seen.add(old.lower())
        out.append((old, heard, why))
        if len(out) >= 3:
            break
    return out


def by_id(lang, sid):
    for s in SOUNDS.get(lang, []):
        if s["id"] == sid:
            return s
    return None
