"""Québec phrases, the free starter set. Plain Python (no Anvil imports): the browser and the server share it.

Each one was checked on 2026-12-26 against the page in `src`: the OQLF's Vitrine linguistique, the Usito dictionary
(Université de Sherbrooke), or a journal article for the -tu question. A larger set can be uploaded on Admin -> Phrases
(server Extras.py). No native speaker of Québec French has read the example sentences yet.

mood = the mood it fits (tones.KEYS); reg = "anyone" (works everywhere), "relaxed" (friends, colleagues you know) or
"hear" (you will hear it, but there is a safer thing to say at work); std = what a textbook or somebody in France says.
"""

GDT = "https://vitrinelinguistique.oqlf.gouv.qc.ca/fiche-gdt/fiche/"
USITO = "https://usito.usherbrooke.ca/définitions/"
LIST = "https://vitrinelinguistique.oqlf.gouv.qc.ca/ressources-linguistiques/chroniques/lheure-juste-sur-les-expressions-quebecoises"

REG = {"anyone": "Fine with anyone", "relaxed": "Relaxed: friends and people you know", "hear": "You'll hear it. Say the other one at work"}

FREE = [
    {"id": "allo", "mood": "Impressed", "text": "Allô ! Comment ça va ?", "std": "Salut ! Comment ça va ?", "en": "Hi! How are you?", "reg": "relaxed",
     "note": "In Québec allô isn't only for the phone: it greets friends face to face. To a client or your boss, bonjour.", "src": USITO + "allô"},
    {"id": "correct", "mood": "Basic", "text": "C'est correct, merci.", "std": "C'est bon, merci.", "en": "It's fine, thanks.", "reg": "relaxed",
     "note": "Someone offers a bag, a refill, an apology: c'est correct says it's all right. It isn't about being correct.", "src": USITO + "correct"},
    {"id": "finsemaine", "mood": "Colleague", "text": "Bonne fin de semaine !", "std": "Bon week-end !", "en": "Have a good weekend!", "reg": "anyone",
     "note": "Fin de semaine is the weekend, Saturday and Sunday. It is the usual word, on signs and in emails too.", "src": GDT + "8361442/fin-de-semaine"},
    {"id": "depanneur", "mood": "Basic", "text": "Il y a un dépanneur au coin.", "std": "Il y a une supérette au coin.", "en": "There's a corner shop at the corner.", "reg": "anyone",
     "note": "A small shop with long opening hours: milk, bread, snacks. In France a dépanneur is somebody who repairs your car.", "src": GDT + "1299675/depanneur"},
    {"id": "diner", "mood": "Colleague", "text": "On dîne ensemble à midi ?", "std": "On déjeune ensemble à midi ?", "en": "Shall we have lunch together at noon?", "reg": "anyone",
     "note": "The meals move: déjeuner is breakfast, dîner is lunch, souper is the evening meal. Ask for a time and nobody waits alone.", "src": GDT + "26511882/diner"},
    {"id": "magasiner", "mood": "Basic", "text": "Je vais magasiner cet après-midi.", "std": "Je vais faire du shopping cet après-midi.", "en": "I'm going shopping this afternoon.", "reg": "anyone",
     "note": "The recommended verb in Québec. You can also magasiner something: compare prices before you buy.", "src": GDT + "8357752/magasiner"},
    {"id": "tantot", "mood": "Basic", "text": "On se voit tantôt.", "std": "On se voit tout à l'heure.", "en": "See you later today.", "reg": "anyone",
     "note": "Tantôt is later today, or earlier today: the verb tells you which. It is always the same day.", "src": USITO + "tantôt"},
    {"id": "jaser", "mood": "Impressed", "text": "On va jaser autour d'un café ?", "std": "On va bavarder autour d'un café ?", "en": "Shall we have a chat over coffee?", "reg": "relaxed",
     "note": "A friendly chat with no agenda. A colleague who says it is being warm, not calling a meeting.", "src": USITO + "jaser"},
    {"id": "patate", "mood": "Sad", "text": "Lâche pas la patate !", "std": "Tiens bon !", "en": "Hang in there!", "reg": "relaxed",
     "note": "Literally: don't let go of the potato. Said to cheer on a friend who is struggling.", "src": LIST},
    {"id": "jus", "mood": "Frustrated", "text": "Je suis dans le jus.", "std": "Je suis débordé.", "en": "I'm swamped.", "reg": "relaxed",
     "note": "For a day with too much work. Fine among colleagues; in an email to a client, je suis débordé (débordée for a woman).", "src": LIST},
    {"id": "pantoute", "mood": "Stupid", "text": "C'est pas grave pantoute.", "std": "Ce n'est pas grave du tout.", "en": "It's not a big deal at all.", "reg": "relaxed",
     "note": "Pantoute means not at all. Very relaxed: friends and family.", "src": USITO + "pantoute"},
    {"id": "blonde", "mood": "Lover", "text": "Je te présente ma blonde.", "std": "Je te présente ma copine.", "en": "This is my girlfriend.", "reg": "relaxed",
     "note": "Blonde is a girlfriend or wife, whatever her hair colour. For a boyfriend or husband people say mon chum.", "src": USITO + "blonde"},
    {"id": "ctu", "mood": "Impressed", "text": "C'est-tu loin ?", "std": "C'est loin ?", "en": "Is it far?", "reg": "relaxed",
     "note": "This tu doesn't mean you: it only turns the sentence into a yes or no question. You'll hear it all day. Spoken only, never in writing.",
     "src": "https://cambridge.org/core/journals/journal-of-french-language-studies/article/partial-interrogatives-in-quebec-french-a-diachronic-look-at-a-spreading-variant/E545B1564D2FA308C2CEAFC3C41EE23B"},
    {"id": "bienvenue", "mood": "Client", "text": "Bienvenue !", "std": "De rien. / Je vous en prie.", "en": "You're welcome!", "reg": "hear",
     "note": "After your merci you'll hear bienvenue. The OQLF advises against it in this sense, so answer a client with je vous en prie.",
     "src": "https://vitrinelinguistique.oqlf.gouv.qc.ca/21469/les-emprunts-a-langlais/emprunts-semantiques/emploi-deconseille-de-lemprunt-bienvenue"},
    {"id": "bonmatin", "mood": "Boss", "text": "Bon matin !", "std": "Bonjour !", "en": "Good morning!", "reg": "hear",
     "note": "Common and friendly, but some people dislike it. Bonjour is right at any hour and with anyone.",
     "src": "https://vitrinelinguistique.oqlf.gouv.qc.ca/22656/les-emprunts-a-langlais/emprunts-morphologiques/emploi-de-bon-matin"},
]

TU_NOTE = ("Tu comes sooner in Québec than in France: people often say it at the first meeting, and it is common at work. "
           "Vous still suits a stranger, an older person or your boss, and it is never wrong to wait until they offer tu.")
TU_SRC = ("https://vitrinelinguistique.oqlf.gouv.qc.ca/25140/la-redaction-et-la-communication/protocole-et-activites-publiques/"
          "contextes-demploi-du-vouvoiement-et-du-tutoiement")


def by_id(qid, items=None):
    for q in (items or FREE):
        if q["id"] == qid:
            return q
    return None
