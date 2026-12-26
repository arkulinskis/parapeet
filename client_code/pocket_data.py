"""The free pocket pack: 48 travel phrases in French, Spanish and Italian, and likely answers to them. Plain Python (no
Anvil imports): the browser and the server share it, and it works with no network because it ships with the app.

TRAVEL  one dict per phrase: id, place (PLACES), en, and per language (what you say to a stranger, what you say to a
        friend or "" when it is the same). care=True marks health and emergency phrases: those are never behind a price.
REPLIES what people are likely to answer. Key = a travel id, or "<LineID>-<mood>" for one of the sample phrases every
        visitor sees. Per language three [answer, key word, English]. The key word is always a word of the answer
        (tools/testing/test_pocket.py checks it). More sets can be uploaded on Admin -> Phrases (server Extras.py).
Voices: theme/assets/pv-<lang>-<group>.json, made with a local text-to-speech tool (tools/voices.py).
"""

PLACES = [
    ("meet", "Meeting people", "users"), ("cafe", "Cafés and restaurants", "coffee"), ("transit", "Trains and buses", "train"),
    ("hotel", "Hotel", "bed"), ("shop", "Shops", "bag"), ("street", "In the street", "map"), ("health", "Health and emergencies", "cross"),
]


def _t(tid, place, en, fr, es, it, care=False):
    def pair(v):
        return v if isinstance(v, tuple) else (v, "")
    return {"id": tid, "place": place, "en": en, "fr": pair(fr), "es": pair(es), "it": pair(it), "care": care}


TRAVEL = [
    _t("hello", "meet", "Hello! I don't speak it very well, but I'm learning.",
       ("Bonjour ! Je ne parle pas très bien français, mais j'apprends.", "Salut ! Je ne parle pas très bien français, mais j'apprends."),
       "¡Hola! No hablo muy bien español, pero estoy aprendiendo.",
       ("Buongiorno! Non parlo molto bene l'italiano, ma sto imparando.", "Ciao! Non parlo molto bene l'italiano, ma sto imparando.")),
    _t("slow", "meet", "Could you speak more slowly, please?",
       ("Pourriez-vous parler plus lentement, s'il vous plaît ?", "Tu peux parler plus lentement, s'il te plaît ?"),
       ("¿Podría hablar más despacio, por favor?", "¿Puedes hablar más despacio, por favor?"),
       ("Potrebbe parlare più lentamente, per favore?", "Puoi parlare più lentamente, per favore?")),
    _t("repeat", "meet", "Sorry, can you say that again?",
       ("Pardon, vous pouvez répéter ?", "Pardon, tu peux répéter ?"),
       ("Perdone, ¿puede repetirlo?", "Perdona, ¿puedes repetirlo?"),
       ("Scusi, può ripetere?", "Scusa, puoi ripetere?")),
    _t("write", "meet", "Can you write it down for me, please?",
       ("Vous pouvez me l'écrire, s'il vous plaît ?", "Tu peux me l'écrire, s'il te plaît ?"),
       ("¿Me lo puede escribir, por favor?", "¿Me lo puedes escribir, por favor?"),
       ("Me lo può scrivere, per favore?", "Me lo puoi scrivere, per favore?")),
    _t("english", "meet", "Do you speak English?",
       ("Parlez-vous anglais ?", "Tu parles anglais ?"), ("¿Habla inglés?", "¿Hablas inglés?"), ("Parla inglese?", "Parli inglese?")),
    _t("name", "meet", "What's your name?",
       ("Comment vous appelez-vous ?", "Comment tu t'appelles ?"), ("¿Cómo se llama?", "¿Cómo te llamas?"),
       ("Come si chiama?", "Come ti chiami?")),
    _t("kind", "meet", "Thank you so much, that's very kind of you.",
       "Merci beaucoup, c'est très gentil.", ("Muchas gracias, es muy amable.", "Muchas gracias, eres muy amable."),
       ("Grazie mille, è molto gentile.", "Grazie mille, sei molto gentile.")),
    _t("table", "cafe", "Hello, a table for two, please.",
       "Bonjour, une table pour deux, s'il vous plaît.", "Hola, una mesa para dos, por favor.",
       "Buongiorno, un tavolo per due, per favore."),
    _t("order", "cafe", "I'll have the dish of the day, please.",
       "Je vais prendre le plat du jour, s'il vous plaît.", "Para mí, el plato del día, por favor.",
       "Prendo il piatto del giorno, per favore."),
    _t("coffee", "cafe", "A coffee, please.", "Un café, s'il vous plaît.", "Un café, por favor.", "Un caffè, per favore."),
    _t("water", "cafe", "Some tap water, please.", "Une carafe d'eau, s'il vous plaît.", "Un vaso de agua del grifo, por favor.",
       "Un bicchiere d'acqua del rubinetto, per favore."),
    _t("allergy", "cafe", "I'm allergic to nuts. Are there any in this dish?",
       "J'ai une allergie aux fruits à coque. Est-ce qu'il y en a dans ce plat ?",
       "Tengo alergia a los frutos secos. ¿Este plato los lleva?",
       "Ho un'allergia alla frutta a guscio. Ce n'è in questo piatto?", care=True),
    _t("meat", "cafe", "What do you have without meat?", "Qu'est-ce que vous avez sans viande ?", "¿Qué tienen sin carne?",
       "Che cosa avete senza carne?"),
    _t("bill", "cafe", "The bill, please.", "L'addition, s'il vous plaît.", "La cuenta, por favor.", "Il conto, per favore."),
    _t("card", "cafe", "Can I pay by card?", "Je peux payer par carte ?", "¿Puedo pagar con tarjeta?", "Posso pagare con la carta?"),
    _t("station", "transit", "Excuse me, where is the station?",
       ("Excusez-moi, où est la gare ?", "Excuse-moi, elle est où, la gare ?"),
       ("Perdone, ¿dónde está la estación?", "Perdona, ¿dónde está la estación?"),
       ("Scusi, dov'è la stazione?", "Scusa, dov'è la stazione?")),
    _t("ticket", "transit", "A ticket to the city centre, please.", "Un billet pour le centre-ville, s'il vous plaît.",
       "Un billete para el centro, por favor.", "Un biglietto per il centro, per favore."),
    _t("platform", "transit", "Which platform does the train leave from?", "Le train part de quel quai ?",
       "¿De qué andén sale el tren?", "Da quale binario parte il treno?"),
    _t("bus", "transit", "Is this the bus to the airport?", "C'est bien le bus pour l'aéroport ?",
       "¿Este es el autobús para el aeropuerto?", "È questo l'autobus per l'aeroporto?"),
    _t("next", "transit", "What time does the next one leave?", "À quelle heure part le prochain ?", "¿A qué hora sale el próximo?",
       "A che ora parte il prossimo?"),
    _t("seat", "transit", "Is this seat free?", "Cette place est libre ?", "¿Está libre este asiento?", "È libero questo posto?"),
    _t("change", "transit", "Do I have to change?", "Est-ce qu'il faut changer ?", "¿Hay que hacer transbordo?", "Bisogna cambiare?"),
    _t("taxi", "transit", "Can you take me to this address?", "Pouvez-vous m'emmener à cette adresse ?",
       "¿Me puede llevar a esta dirección?", "Può portarmi a questo indirizzo?"),
    _t("booking", "hotel", "Hello, I have a reservation.", "Bonjour, j'ai une réservation.", "Hola, tengo una reserva.",
       "Buongiorno, ho una prenotazione."),
    _t("suitcase", "hotel", "Can I leave my suitcase here?", "Je peux laisser ma valise ici ?", "¿Puedo dejar mi maleta aquí?",
       "Posso lasciare qui la valigia?"),
    _t("wifi", "hotel", "What's the wifi password?", "Quel est le mot de passe du wifi ?", "¿Cuál es la contraseña del wifi?",
       "Qual è la password del wifi?"),
    _t("shower", "hotel", "The shower isn't working. Can you come and look?", "La douche ne marche pas. Vous pouvez venir voir ?",
       "La ducha no funciona. ¿Puede venir a verla?", "La doccia non funziona. Può venire a vedere?"),
    _t("checkout", "hotel", "What time do we have to leave the room?", "À quelle heure faut-il libérer la chambre ?",
       "¿A qué hora hay que dejar la habitación?", "A che ora bisogna lasciare la camera?"),
    _t("breakfast", "hotel", "Is breakfast included?", "Le petit-déjeuner est compris ?", "¿El desayuno está incluido?",
       "La colazione è inclusa?"),
    _t("price", "shop", "How much is it?", "Combien ça coûte ?", "¿Cuánto cuesta?", "Quanto costa?"),
    _t("looking", "shop", "I'm just looking, thank you.", "Je regarde seulement, merci.", "Solo estoy mirando, gracias.",
       "Sto solo guardando, grazie."),
    _t("size", "shop", "Do you have it in another size?", "Vous l'avez dans une autre taille ?", "¿Lo tiene en otra talla?",
       "Ce l'ha in un'altra taglia?"),
    _t("try", "shop", "Can I try it on?", "Je peux l'essayer ?", "¿Me lo puedo probar?", "Posso provarlo?"),
    _t("bag", "shop", "Do you have a bag, please?", "Vous avez un sac, s'il vous plaît ?", "¿Tiene una bolsa, por favor?",
       "Ha un sacchetto, per favore?"),
    _t("return", "shop", "I'd like to return this.", "Je voudrais rendre cet article.", "Quisiera devolver este artículo.",
       "Vorrei restituire questo articolo."),
    _t("toilet", "street", "Where are the toilets, please?", "Où sont les toilettes, s'il vous plaît ?",
       "¿Dónde está el baño, por favor?", "Dov'è il bagno, per favore?"),
    _t("lost", "street", "I can't find my way. Can you help me?",
       ("Je ne trouve pas mon chemin. Vous pouvez m'aider ?", "Je ne trouve pas mon chemin. Tu peux m'aider ?"),
       ("No encuentro el camino. ¿Me puede ayudar?", "No encuentro el camino. ¿Me puedes ayudar?"),
       ("Non trovo la strada. Mi può aiutare?", "Non trovo la strada. Mi puoi aiutare?")),
    _t("far", "street", "Is it far on foot?", "C'est loin à pied ?", "¿Está lejos a pie?", "È lontano a piedi?"),
    _t("photo", "street", "Can you take a photo of us?",
       ("Vous pouvez nous prendre en photo ?", "Tu peux nous prendre en photo ?"),
       ("¿Nos puede sacar una foto?", "¿Nos puedes sacar una foto?"), ("Ci può fare una foto?", "Ci puoi fare una foto?")),
    _t("open", "street", "How late is it open?", "C'est ouvert jusqu'à quelle heure ?", "¿Hasta qué hora está abierto?",
       "Fino a che ora è aperto?"),
    _t("help", "health", "Help! Call an ambulance!", "Au secours ! Appelez une ambulance !", "¡Socorro! ¡Llame a una ambulancia!",
       "Aiuto! Chiami un'ambulanza!", care=True),
    _t("doctor", "health", "I need a doctor.", "J'ai besoin d'un médecin.", "Necesito un médico.", "Ho bisogno di un medico.", care=True),
    _t("pharmacy", "health", "Where is the nearest pharmacy?", "Où est la pharmacie la plus proche ?",
       "¿Dónde está la farmacia más cercana?", "Dov'è la farmacia più vicina?", care=True),
    _t("hurts", "health", "It hurts here.", "J'ai mal ici.", "Me duele aquí.", "Mi fa male qui.", care=True),
    _t("reaction", "health", "I'm having an allergic reaction.", "Je fais une réaction allergique.",
       "Estoy teniendo una reacción alérgica.", "Ho una reazione allergica.", care=True),
    _t("medicine", "health", "I need this medicine.", "Il me faut ce médicament.", "Necesito este medicamento.",
       "Mi serve questo medicinale.", care=True),
    _t("stolen", "health", "My bag has been stolen.", "On m'a volé mon sac.", "Me han robado el bolso.", "Mi hanno rubato la borsa.", care=True),
    _t("police", "health", "Where is the police station?", "Où est le commissariat de police ?", "¿Dónde está la comisaría?",
       "Dov'è il commissariato di polizia?", care=True),
]

REPLIES: dict = {
    "station": {
        "fr": [["C'est tout droit, puis à gauche.", "gauche", "Straight on, then left."],
               ["Vous y êtes presque, c'est derrière vous.", "derrière", "You're nearly there, it's behind you."],
               ["C'est à dix minutes à pied.", "dix", "It's ten minutes on foot."]],
        "es": [["Siga todo recto y luego a la izquierda.", "izquierda", "Go straight on, then left."],
               ["Está justo detrás de usted.", "detrás", "It's right behind you."],
               ["Está a diez minutos a pie.", "diez", "It's ten minutes on foot."]],
        "it": [["Vada sempre dritto, poi a sinistra.", "sinistra", "Go straight on, then left."],
               ["È proprio dietro di Lei.", "dietro", "It's right behind you."],
               ["È a dieci minuti a piedi.", "dieci", "It's ten minutes on foot."]]},
    "platform": {
        "fr": [["Voie sept, au bout du quai.", "sept", "Track seven, at the end of the platform."],
               ["Il est annoncé avec vingt minutes de retard.", "retard", "It's announced twenty minutes late."],
               ["Regardez le tableau, ce n'est pas encore affiché.", "tableau", "Look at the board, it isn't up yet."]],
        "es": [["Del andén siete, al fondo.", "siete", "From platform seven, at the far end."],
               ["Lleva veinte minutos de retraso.", "retraso", "It's twenty minutes late."],
               ["Mire la pantalla, todavía no aparece.", "pantalla", "Look at the screen, it isn't up yet."]],
        "it": [["Dal binario sette, in fondo.", "sette", "From platform seven, at the far end."],
               ["È in ritardo di venti minuti.", "ritardo", "It's twenty minutes late."],
               ["Guardi il tabellone, non è ancora indicato.", "tabellone", "Look at the board, it isn't up yet."]]},
    "ticket": {
        "fr": [["Aller simple ou aller-retour ?", "retour", "One way or return?"], ["C'est pour aujourd'hui ?", "aujourd'hui", "Is it for today?"],
               ["Il y en a un dans cinq minutes.", "cinq", "There's one in five minutes."]],
        "es": [["¿Solo ida o ida y vuelta?", "vuelta", "One way or return?"], ["¿Es para hoy?", "hoy", "Is it for today?"],
               ["Hay uno en cinco minutos.", "cinco", "There's one in five minutes."]],
        "it": [["Solo andata o andata e ritorno?", "ritorno", "One way or return?"], ["È per oggi?", "oggi", "Is it for today?"],
               ["Ce n'è uno tra cinque minuti.", "cinque", "There's one in five minutes."]]},
    "bus": {
        "fr": [["Non, prenez le numéro douze.", "douze", "No, take number twelve."],
               ["Oui, montez, on part tout de suite.", "montez", "Yes, get on, we're leaving right away."],
               ["Oui, mais c'est l'arrêt d'en face.", "face", "Yes, but it's the stop across the road."]],
        "es": [["No. Tome el número doce.", "doce", "No, take number twelve."],
               ["Sí, suba, salimos ahora mismo.", "suba", "Yes, get on, we're leaving right away."],
               ["Sí, pero es la parada de enfrente.", "enfrente", "Yes, but it's the stop across the road."]],
        "it": [["No, prenda il numero dodici.", "dodici", "No, take number twelve."],
               ["Sì, salga, partiamo subito.", "salga", "Yes, get on, we're leaving right away."],
               ["Sì, ma è la fermata di fronte.", "fronte", "Yes, but it's the stop across the road."]]},
    "table": {
        "fr": [["Vous avez réservé ?", "réservé", "Do you have a booking?"], ["À l'intérieur ou en terrasse ?", "terrasse", "Inside or on the terrace?"],
               ["C'est complet, revenez vers neuf heures.", "complet", "We're full, come back around nine."]],
        "es": [["¿Tienen reserva?", "reserva", "Do you have a booking?"], ["¿Dentro o en la terraza?", "terraza", "Inside or on the terrace?"],
               ["Está completo, vuelvan sobre las nueve.", "completo", "We're full, come back around nine."]],
        "it": [["Avete prenotato?", "prenotato", "Do you have a booking?"], ["Dentro o in terrazza?", "terrazza", "Inside or on the terrace?"],
               ["È tutto pieno, tornate verso le nove.", "pieno", "We're full, come back around nine."]]},
    "order": {
        "fr": [["Il n'y en a plus, désolé.", "plus", "There's none left, sorry."], ["Et comme boisson ?", "boisson", "And to drink?"],
               ["Quelle cuisson pour la viande ?", "cuisson", "How would you like the meat cooked?"]],
        "es": [["Se nos ha acabado, lo siento.", "acabado", "We've run out, sorry."], ["¿Y para beber?", "beber", "And to drink?"],
               ["¿Cómo quiere la carne?", "carne", "How would you like the meat?"]],
        "it": [["È finito, mi dispiace.", "finito", "It's finished, sorry."], ["E da bere?", "bere", "And to drink?"],
               ["Come vuole la carne?", "carne", "How would you like the meat?"]]},
    "coffee": {
        "fr": [["Sur place ou à emporter ?", "emporter", "For here or to take away?"], ["Avec du lait ?", "lait", "With milk?"],
               ["Autre chose ?", "autre", "Anything else?"]],
        "es": [["¿Para tomar aquí o para llevar?", "llevar", "For here or to take away?"], ["¿Con leche?", "leche", "With milk?"],
               ["¿Algo más?", "más", "Anything else?"]],
        "it": [["Al banco o al tavolo?", "banco", "At the bar or at a table?"], ["Macchiato o normale?", "macchiato", "With a dash of milk, or plain?"],
               ["Desidera altro?", "altro", "Would you like anything else?"]]},
    "card": {
        "fr": [["Oui, sans contact si vous voulez.", "contact", "Yes, contactless if you like."],
               ["À partir de dix euros seulement.", "dix", "Only from ten euros up."], ["Désolé, espèces uniquement.", "espèces", "Sorry, cash only."]],
        "es": [["Sí, acerque la tarjeta.", "acerque", "Yes, tap the card."], ["Solo a partir de diez euros.", "diez", "Only from ten euros up."],
               ["Lo siento, solo efectivo.", "efectivo", "Sorry, cash only."]],
        "it": [["Sì, appoggi pure la carta.", "appoggi", "Yes, just tap the card."], ["Solo sopra i dieci euro.", "dieci", "Only above ten euros."],
               ["Mi dispiace, solo contanti.", "contanti", "Sorry, cash only."]]},
    "allergy": {
        "fr": [["Oui, il y en a dans la sauce.", "sauce", "Yes, there are some in the sauce."], ["Je vais demander en cuisine.", "cuisine", "I'll ask in the kitchen."],
               ["Non, ce plat n'en contient pas.", "non", "No, this dish doesn't contain any."]],
        "es": [["Sí, hay en la salsa.", "salsa", "Yes, there are some in the sauce."], ["Voy a preguntar en la cocina.", "cocina", "I'll ask in the kitchen."],
               ["No, este plato no los lleva.", "no", "No, this dish doesn't contain any."]],
        "it": [["Sì, ce n'è nella salsa.", "salsa", "Yes, there are some in the sauce."], ["Chiedo in cucina.", "cucina", "I'll ask in the kitchen."],
               ["No, in questo piatto non ce n'è.", "no", "No, this dish doesn't contain any."]]},
    "booking": {
        "fr": [["C'est à quel nom ?", "nom", "What name is it under?"], ["Votre pièce d'identité, s'il vous plaît.", "identité", "Your ID, please."],
               ["La chambre sera prête à quinze heures.", "quinze", "The room will be ready at three."]],
        "es": [["¿A nombre de quién?", "nombre", "What name is it under?"], ["Su documento, por favor.", "documento", "Your ID, please."],
               ["La habitación estará lista a las tres.", "tres", "The room will be ready at three."]],
        "it": [["A che nome?", "nome", "What name is it under?"], ["Un documento, per favore.", "documento", "Your ID, please."],
               ["La camera sarà pronta alle tre.", "tre", "The room will be ready at three."]]},
    "breakfast": {
        "fr": [["Oui, de sept heures à dix heures.", "sept", "Yes, from seven to ten."], ["Non, c'est en supplément.", "supplément", "No, it's extra."],
               ["Oui, il est servi au premier étage.", "étage", "Yes, it's served on the first floor."]],
        "es": [["Sí, de siete a diez.", "siete", "Yes, from seven to ten."], ["No, se paga aparte.", "aparte", "No, you pay for it separately."],
               ["Sí, se sirve en la primera planta.", "planta", "Yes, it's served on the first floor."]],
        "it": [["Sì, dalle sette alle dieci.", "sette", "Yes, from seven to ten."], ["No, si paga a parte.", "parte", "No, you pay for it separately."],
               ["Sì, è servita al primo piano.", "piano", "Yes, it's served on the first floor."]]},
    "price": {
        "fr": [["Quinze euros pièce.", "quinze", "Fifteen euros each."], ["C'est en solde, moins trente pour cent.", "solde", "It's on sale, thirty percent off."],
               ["Le prix est sur l'étiquette.", "étiquette", "The price is on the label."]],
        "es": [["Quince euros cada uno.", "quince", "Fifteen euros each."], ["Está rebajado, un treinta por ciento menos.", "rebajado", "It's reduced, thirty percent off."],
               ["El precio está en la etiqueta.", "etiqueta", "The price is on the label."]],
        "it": [["Quindici euro l'uno.", "quindici", "Fifteen euros each."], ["È in saldo, il trenta per cento in meno.", "saldo", "It's on sale, thirty percent off."],
               ["Il prezzo è sull'etichetta.", "etichetta", "The price is on the label."]]},
    "size": {
        "fr": [["Je vais voir en réserve.", "réserve", "I'll check in the stockroom."], ["Non, c'est la dernière.", "dernière", "No, it's the last one."],
               ["Quelle taille vous faut-il ?", "taille", "Which size do you need?"]],
        "es": [["Voy a mirar en el almacén.", "almacén", "I'll check in the stockroom."], ["No, es la última.", "última", "No, it's the last one."],
               ["¿Qué talla necesita?", "talla", "Which size do you need?"]],
        "it": [["Guardo in magazzino.", "magazzino", "I'll check in the stockroom."], ["No, è l'ultima.", "ultima", "No, it's the last one."],
               ["Che taglia Le serve?", "taglia", "Which size do you need?"]]},
    "toilet": {
        "fr": [["Au fond à droite.", "droite", "At the back on the right."], ["En bas de l'escalier.", "escalier", "At the bottom of the stairs."],
               ["C'est réservé aux clients.", "clients", "They're for customers only."]],
        "es": [["Al fondo a la derecha.", "derecha", "At the back on the right."], ["Bajando la escalera.", "escalera", "Down the stairs."],
               ["Es solo para clientes.", "clientes", "It's for customers only."]],
        "it": [["In fondo a destra.", "destra", "At the back on the right."], ["Giù per le scale.", "scale", "Down the stairs."],
               ["È solo per i clienti.", "clienti", "It's for customers only."]]},
    "far": {
        "fr": [["Non, c'est à deux rues d'ici.", "deux", "No, it's two streets away."], ["Oui, prenez plutôt le métro.", "métro", "Yes, take the metro instead."],
               ["Un quart d'heure, pas plus.", "quart", "A quarter of an hour, no more."]],
        "es": [["No, está a dos calles.", "dos", "No, it's two streets away."], ["Sí, mejor tome el metro.", "metro", "Yes, take the metro instead."],
               ["Un cuarto de hora, no más.", "cuarto", "A quarter of an hour, no more."]],
        "it": [["No, è a due passi.", "due", "No, it's just round the corner."], ["Sì, prenda piuttosto la metro.", "metro", "Yes, take the metro instead."],
               ["Un quarto d'ora, non di più.", "quarto", "A quarter of an hour, no more."]]},
    "open": {
        "fr": [["On ferme dans dix minutes.", "ferme", "We close in ten minutes."], ["Jusqu'à vingt heures.", "vingt", "Until eight in the evening."],
               ["C'est fermé le lundi.", "lundi", "It's closed on Mondays."]],
        "es": [["Cerramos en diez minutos.", "cerramos", "We close in ten minutes."], ["Hasta las ocho de la tarde.", "ocho", "Until eight in the evening."],
               ["Los lunes está cerrado.", "lunes", "It's closed on Mondays."]],
        "it": [["Chiudiamo tra dieci minuti.", "chiudiamo", "We close in ten minutes."], ["Fino alle otto di sera.", "otto", "Until eight in the evening."],
               ["Il lunedì è chiuso.", "lunedì", "It's closed on Mondays."]]},
    "pharmacy": {
        "fr": [["Au coin de la rue, avec la croix verte.", "coin", "On the corner, with the green cross."],
               ["Elle est fermée, allez à celle de garde.", "garde", "It's closed, go to the one on duty."],
               ["Traversez la place, c'est en face.", "place", "Cross the square, it's opposite."]],
        "es": [["En la esquina, con la cruz verde.", "esquina", "On the corner, with the green cross."],
               ["Está cerrada, vaya a la de guardia.", "guardia", "It's closed, go to the one on duty."],
               ["Cruce la plaza, está enfrente.", "plaza", "Cross the square, it's opposite."]],
        "it": [["All'angolo, con la croce verde.", "angolo", "On the corner, with the green cross."],
               ["È chiusa, vada a quella di turno.", "turno", "It's closed, go to the one on duty."],
               ["Attraversi la piazza, è di fronte.", "piazza", "Cross the square, it's opposite."]]},
    "doctor": {
        "fr": [["C'est urgent ?", "urgent", "Is it urgent?"], ["Où avez-vous mal ?", "mal", "Where does it hurt?"],
               ["Asseyez-vous, j'appelle quelqu'un.", "asseyez", "Sit down, I'm calling someone."]],
        "es": [["¿Es urgente?", "urgente", "Is it urgent?"], ["¿Dónde le duele?", "duele", "Where does it hurt?"],
               ["Siéntese, llamo a alguien.", "siéntese", "Sit down, I'm calling someone."]],
        "it": [["È urgente?", "urgente", "Is it urgent?"], ["Dove Le fa male?", "male", "Where does it hurt?"],
               ["Si sieda, chiamo qualcuno.", "sieda", "Sit down, I'm calling someone."]]},
    # ---- answers to the sample phrases every visitor sees
    "1-Basic": {
        "fr": [["Ça va bien, et vous ?", "bien", "I'm well, and you?"], ["Un peu fatigué, mais ça va.", "fatigué", "A bit tired, but fine."],
               ["On fait aller.", "aller", "Getting by."]],
        "es": [["Muy bien, ¿y tú?", "bien", "Very well, and you?"], ["Un poco cansado, pero bien.", "cansado", "A bit tired, but fine."],
               ["Vamos tirando.", "tirando", "Getting by."]],
        "it": [["Tutto bene, e tu?", "bene", "All good, and you?"], ["Un po' stanco, ma bene.", "stanco", "A bit tired, but fine."],
               ["Si tira avanti.", "avanti", "Getting by."]]},
    "1-Boss": {
        "fr": [["Très bonne, merci. Et vous ?", "merci", "Very good, thank you. And you?"], ["Chargée, comme toujours.", "chargée", "Busy, as always."],
               ["Oui, mais je suis en retard.", "retard", "Yes, but I'm running late."]],
        "es": [["Muy bueno, gracias. ¿Y usted?", "gracias", "Very good, thank you. And you?"], ["Cargado, como siempre.", "cargado", "Busy, as always."],
               ["Sí, pero llego tarde.", "tarde", "Yes, but I'm running late."]],
        "it": [["Ottima, grazie. E Lei?", "grazie", "Very good, thank you. And you?"], ["Piena, come sempre.", "piena", "Busy, as always."],
               ["Sì, ma sono in ritardo.", "ritardo", "Yes, but I'm running late."]]},
    "1-Lover": {
        "fr": [["Mieux, maintenant que tu es là.", "mieux", "Better, now that you're here."], ["Un peu fatigué, je dors mal.", "fatigué", "A bit tired, I'm not sleeping well."],
               ["Bien, et toi, mon cœur ?", "bien", "Good, and you, sweetheart?"]],
        "es": [["Mejor, ahora que estás aquí.", "mejor", "Better, now that you're here."], ["Un poco cansado, duermo mal.", "cansado", "A bit tired, I'm not sleeping well."],
               ["Bien, ¿y tú, mi vida?", "bien", "Good, and you, sweetheart?"]],
        "it": [["Meglio, ora che ci sei tu.", "meglio", "Better, now that you're here."], ["Un po' stanco, dormo male.", "stanco", "A bit tired, I'm not sleeping well."],
               ["Bene, e tu, tesoro?", "bene", "Good, and you, sweetheart?"]]},
    "5-Basic": {
        "fr": [["Oui, quelle est la date limite ?", "date", "Yes, what's the deadline?"], ["Non, tout est clair.", "clair", "No, everything's clear."],
               ["Qui s'occupe du budget ?", "budget", "Who's in charge of the budget?"]],
        "es": [["Sí, ¿cuál es la fecha límite?", "fecha", "Yes, what's the deadline?"], ["No, todo está claro.", "claro", "No, everything's clear."],
               ["¿Quién lleva el presupuesto?", "presupuesto", "Who's in charge of the budget?"]],
        "it": [["Sì, qual è la scadenza?", "scadenza", "Yes, what's the deadline?"], ["No, è tutto chiaro.", "chiaro", "No, everything's clear."],
               ["Chi segue il budget?", "budget", "Who's in charge of the budget?"]]},
    "7-Basic": {
        "fr": [["Bon appétit !", "appétit", "Enjoy your lunch!"], ["Tu me rapportes un sandwich ?", "sandwich", "Can you bring me back a sandwich?"],
               ["Et si quelqu'un appelle ?", "appelle", "And if someone calls?"]],
        "es": [["¡Que aproveche!", "aproveche", "Enjoy your lunch!"], ["¿Me traes un bocadillo?", "bocadillo", "Can you bring me a sandwich?"],
               ["¿Y si llama alguien?", "llama", "And if someone calls?"]],
        "it": [["Buon appetito!", "appetito", "Enjoy your lunch!"], ["Mi porti un panino?", "panino", "Can you bring me a sandwich?"],
               ["E se chiama qualcuno?", "chiama", "And if someone calls?"]]},
    "11-Basic": {
        "fr": [["Maintenant ? J'arrive.", "maintenant", "Now? I'm coming."], ["Tu sais pourquoi ?", "pourquoi", "Do you know why?"],
               ["Dis-lui que je finis un appel.", "appel", "Tell him I'm finishing a call."]],
        "es": [["¿Ahora? Ya voy.", "ahora", "Now? I'm coming."], ["¿Sabes por qué?", "sabes", "Do you know why?"],
               ["Dile que termino una llamada.", "llamada", "Tell him I'm finishing a call."]],
        "it": [["Adesso? Arrivo.", "adesso", "Now? I'm coming."], ["Sai perché?", "perché", "Do you know why?"],
               ["Digli che finisco una telefonata.", "telefonata", "Tell him I'm finishing a call."]]},
    "13-Basic": {
        "fr": [["Ça va durer longtemps ?", "longtemps", "Will it last long?"], ["J'ai une lampe sur mon téléphone.", "lampe", "I have a torch on my phone."],
               ["Vous avez sauvegardé ?", "sauvegardé", "Did you save your work?"]],
        "es": [["¿Va a durar mucho?", "mucho", "Will it last long?"], ["Tengo una linterna en el móvil.", "linterna", "I have a torch on my phone."],
               ["¿Han guardado el trabajo?", "guardado", "Did you save your work?"]],
        "it": [["Durerà molto?", "molto", "Will it last long?"], ["Ho una torcia sul telefono.", "torcia", "I have a torch on my phone."],
               ["Avete salvato il lavoro?", "salvato", "Did you save your work?"]]},
    "17-Basic": {
        "fr": [["Bien sûr, donnez-moi deux minutes.", "minutes", "Of course, give me two minutes."], ["Il est correct, je viens de le vérifier.", "correct", "It's right, I've just checked it."],
               ["Je n'ai pas accès à la base.", "accès", "I don't have access to the database."]],
        "es": [["Claro, deme dos minutos.", "minutos", "Of course, give me two minutes."], ["Es correcta, acabo de revisarla.", "correcta", "It's right, I've just checked it."],
               ["No tengo acceso a la base de datos.", "acceso", "I don't have access to the database."]],
        "it": [["Certo, mi dia due minuti.", "minuti", "Of course, give me two minutes."], ["È corretto, l'ho appena controllato.", "corretto", "It's right, I've just checked it."],
               ["Non ho accesso al database.", "accesso", "I don't have access to the database."]]},
    "19-Basic": {
        "fr": [["De rien, c'était avec plaisir.", "plaisir", "You're welcome, it was a pleasure."], ["Merci, on a fait ça ensemble.", "ensemble", "Thanks, we did it together."],
               ["Tu me dois un café !", "café", "You owe me a coffee!"]],
        "es": [["De nada, fue un placer.", "placer", "You're welcome, it was a pleasure."], ["Gracias, lo hicimos juntos.", "juntos", "Thanks, we did it together."],
               ["¡Me debes un café!", "café", "You owe me a coffee!"]],
        "it": [["Figurati, è stato un piacere.", "piacere", "You're welcome, it was a pleasure."], ["Grazie, l'abbiamo fatto insieme.", "insieme", "Thanks, we did it together."],
               ["Mi devi un caffè!", "caffè", "You owe me a coffee!"]]},
    "23-Basic": {
        "fr": [["Oui, tiens, garde-le.", "garde", "Sure, here, keep it."], ["Désolé, je n'en ai qu'un.", "désolé", "Sorry, I only have one."],
               ["D'accord, mais tu me le rends.", "rends", "OK, but you give it back."]],
        "es": [["Claro, toma, quédatelo.", "toma", "Sure, here, keep it."], ["Lo siento, solo tengo uno.", "siento", "Sorry, I only have one."],
               ["Vale, pero me lo devuelves.", "devuelves", "OK, but you give it back."]],
        "it": [["Certo, tieni pure.", "tieni", "Sure, here, take it."], ["Mi dispiace, ne ho solo una.", "dispiace", "Sorry, I only have one."],
               ["Va bene, ma me la ridai.", "ridai", "OK, but you give it back."]]},
    "25-Basic": {
        "fr": [["Parfait, j'attends votre message.", "message", "Perfect, I'll wait for your message."], ["Ajoutez un point sur les vacances.", "vacances", "Add an item about the holidays."],
               ["C'est à quelle heure, la réunion ?", "heure", "What time is the meeting?"]],
        "es": [["Perfecto, espero su mensaje.", "mensaje", "Perfect, I'll wait for your message."], ["Añada un punto sobre las vacaciones.", "vacaciones", "Add an item about the holidays."],
               ["¿A qué hora es la reunión?", "hora", "What time is the meeting?"]],
        "it": [["Perfetto, aspetto il Suo messaggio.", "messaggio", "Perfect, I'll wait for your message."], ["Aggiunga un punto sulle ferie.", "ferie", "Add an item about the holidays."],
               ["A che ora è la riunione?", "ora", "What time is the meeting?"]]},
    "29-Basic": {
        "fr": [["Oui, on pourrait supprimer une étape.", "étape", "Yes, we could drop a step."], ["Laisse-moi y réfléchir.", "réfléchir", "Let me think about it."],
               ["Non, ça marche bien comme ça.", "marche", "No, it works fine as it is."]],
        "es": [["Sí, podríamos quitar un paso.", "paso", "Yes, we could drop a step."], ["Déjame pensarlo.", "pensarlo", "Let me think about it."],
               ["No, funciona bien así.", "funciona", "No, it works fine as it is."]],
        "it": [["Sì, potremmo togliere un passaggio.", "passaggio", "Yes, we could drop a step."], ["Fammici pensare.", "pensare", "Let me think about it."],
               ["No, va bene così.", "bene", "No, it's fine as it is."]]},
}

# Things you are likely to HEAR on a trip, for the bingo card (16 squares per language; the middle of the list is easy).
HEARD: dict = {
    "fr": [["Bonjour !", "Hello! (when you walk in)"], ["Bonne journée !", "Have a nice day!"], ["Et avec ceci ?", "Anything else with that?"],
           ["Sur place ou à emporter ?", "For here or to take away?"], ["Vous avez réservé ?", "Do you have a booking?"], ["Bon appétit !", "Enjoy your meal!"],
           ["C'est complet.", "We're full."], ["Un instant, s'il vous plaît.", "One moment, please."], ["Je vous en prie.", "You're welcome."],
           ["Prochain arrêt.", "Next stop."], ["Vous désirez ?", "What would you like?"], ["Ça marche.", "OK, that works."],
           ["Sans contact ?", "Contactless?"], ["Pas de souci.", "No problem."], ["Bonne soirée !", "Have a good evening!"], ["À bientôt !", "See you soon!"]],
    "es": [["¡Buenas!", "Hi! (any time of day)"], ["¿Qué le pongo?", "What can I get you?"], ["¿Algo más?", "Anything else?"],
           ["¿Para tomar aquí o para llevar?", "For here or to take away?"], ["¿Tienen reserva?", "Do you have a booking?"], ["¡Que aproveche!", "Enjoy your meal!"],
           ["Está completo.", "We're full."], ["Un momento, por favor.", "One moment, please."], ["De nada.", "You're welcome."],
           ["Próxima parada.", "Next stop."], ["¿Efectivo o tarjeta?", "Cash or card?"], ["Vale.", "OK."],
           ["¿Le puedo ayudar?", "Can I help you?"], ["No pasa nada.", "It's no problem."], ["¡Buenas noches!", "Good evening! / Good night!"], ["¡Hasta luego!", "See you later!"]],
    "it": [["Buongiorno!", "Good morning! / Hello!"], ["Prego.", "You're welcome. / After you."], ["Desidera?", "What would you like?"],
           ["Altro?", "Anything else?"], ["Avete prenotato?", "Do you have a booking?"], ["Buon appetito!", "Enjoy your meal!"],
           ["Siamo al completo.", "We're full."], ["Un attimo, per favore.", "One moment, please."], ["Contanti o carta?", "Cash or card?"],
           ["Prossima fermata.", "Next stop."], ["Al banco o al tavolo?", "At the bar or at a table?"], ["Va bene.", "OK."],
           ["Posso aiutarLa?", "Can I help you?"], ["Non c'è problema.", "No problem."], ["Buona serata!", "Have a good evening!"], ["Arrivederci!", "Goodbye!"]],
}


def by_id(tid):
    for p in TRAVEL:
        if p["id"] == tid:
            return p
    return None


def text(p, lang, friend=False):
    """What you say to a stranger, or to a friend when that is different."""
    formal, familiar = p[lang]
    return familiar if (friend and familiar) else formal


def place_name(place):
    for key, label, icon in PLACES:
        if key == place:
            return label
    return ""


def sets():
    """The reply sets in a good order for a beginner: travel first, then the sample phrases."""
    return list(REPLIES.keys())
