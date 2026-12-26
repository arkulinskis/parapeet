from anvil import *
import anvil.js

from ._anvil_designer import LandingTemplate
from ... import langs, phrases, pocket, router, state, tones
from ...Dialogs.LanguagePick import choices

# The hero's live card: "Could you lend me your pen?" in all ten moods (phrase 23 of the free sample) in each
# language, kept here so the front page needs no server call. The same sentences fill the "ten moods" section.
DEMO = {
    "fr": ["Pourrais-tu me prêter ton stylo, s'il te plaît ?",
           "Je l'ai oublié chez moi et j'ai besoin d'écrire quelques notes.",
           "Bien sûr, voici mon stylo, vous pouvez l'emprunter.",
           "J'ai besoin de noter quelques informations importantes.",
           "Je vois que tu es contrarié, mais pourrais-tu me prêter ton stylo, s'il te plaît ? J'en ai vraiment besoin pour prendre des notes.",
           "Je comprends que tu puisses être mécontent, mais pourrais-tu faire preuve d'un peu de compréhension et me prêter ton stylo, s'il te plaît ?",
           "Je sais que tu es triste en ce moment, mais si tu peux me prêter ton stylo, cela me serait d'une grande aide.",
           "Mon amour, pourrais-tu me faire le plus tendre des cadeaux en me prêtant ton stylo ?",
           "Si tu pouvais me prêter ton stylo, je t'en serais vraiment reconnaissant.",
           "Tu peux me prêter ta plume de phénix, s'il te plaît ?"],
    "es": ["¿Me prestas tu bolígrafo, por favor?",
           "Se me olvidó el mío en casa y necesito tomar unas notas.",
           "Por supuesto, aquí tiene mi bolígrafo, puede usarlo.",
           "Necesito anotar unos datos importantes.",
           "Veo que estás molesto, pero ¿podrías prestarme tu bolígrafo, por favor? De verdad lo necesito para tomar notas.",
           "Entiendo que puedas estar descontento, pero ¿podrías ser un poco comprensivo y prestarme tu bolígrafo, por favor?",
           "Sé que estás triste en este momento, pero si puedes prestarme tu bolígrafo, me ayudarías mucho.",
           "Mi amor, ¿me harías el regalo más tierno del mundo prestándome tu bolígrafo?",
           "Si pudieras prestarme tu bolígrafo, te lo agradecería muchísimo.",
           "¿Me prestas tu pluma de fénix, por favor?"],
    "it": ["Mi presteresti la tua penna, per favore?",
           "L'ho dimenticata a casa e devo prendere qualche appunto.",
           "Certo, ecco la mia penna, può prenderla in prestito.",
           "Ho bisogno di annotare alcune informazioni importanti.",
           "Vedo che sei contrariato, ma potresti prestarmi la tua penna, per favore? Mi serve davvero per prendere appunti.",
           "Capisco che tu possa essere scontento, ma potresti essere un po' comprensivo e prestarmi la tua penna, per favore?",
           "So che in questo momento sei triste, ma se puoi prestarmi la tua penna, mi saresti di grande aiuto.",
           "Amore mio, mi faresti il regalo più tenero del mondo prestandomi la tua penna?",
           "Se potessi prestarmi la tua penna, te ne sarei davvero grato.",
           "Mi presti la tua piuma di fenice, per favore?"],
}
DEMO_EN = ["Could you lend me your pen, please?",
           "I forgot it at home and I need to write some notes.",
           "Of course, here is my pen, you can borrow it.",
           "I need to jot down some important information.",
           "I see you're upset, but could you lend me your pen, please? I really need it to take notes.",
           "I understand you may be unhappy, but could you show a little understanding and lend me your pen, please?",
           "I know you're sad right now, but if you can lend me your pen, it would be a great help.",
           "My love, could you give me the most tender of gifts by lending me your pen?",
           "If you could lend me your pen, I would really appreciate it.",
           "Can you lend me your phoenix feather, please?"]
# The gate on the wall: "Hello, how are you?" (phrase 1 of the free sample). Its Colleague, Client and Boss lines say vous / usted / Lei.
WALL = {
    "fr": ["Bonjour, comment ça va ?",
           "Je voulais discuter avec vous de l'avancement du projet.",
           "Bonjour, comment puis-je vous aider aujourd'hui ?",
           "J'espère que vous passez une bonne journée.",
           "Je comprends que tu sois énervé, mais restons calmes et discutons de la situation.",
           "Je ne cherche qu'à établir une communication constructive, malgré ton ton agressif.",
           "Je vois que tu n'es pas dans ton meilleur état. Comment puis-je t'aider ?",
           "Bonjour, comment te sens-tu aujourd'hui ?",
           "Je suis ravi de te voir. Comment se passe ta journée ?",
           "Salut, comment ça tourne dans ton cerveau ?"],
    "es": ["Hola, ¿cómo estás?",
           "Quería hablar con usted sobre el avance del proyecto.",
           "Buenos días, ¿en qué puedo ayudarle hoy?",
           "Espero que usted esté teniendo un buen día.",
           "Entiendo que estés molesto, pero mantengamos la calma y hablemos de la situación.",
           "Solo intento tener una comunicación constructiva, a pesar de tu tono agresivo.",
           "Veo que no estás en tu mejor momento. ¿Cómo puedo ayudarte?",
           "Hola, ¿cómo te sientes hoy?",
           "Me alegra mucho verte. ¿Qué tal va tu día?",
           "Hola, ¿cómo van los engranajes de tu cerebro?"],
    "it": ["Ciao, come va?",
           "Volevo parlare con Lei dell'avanzamento del progetto.",
           "Buongiorno, come posso aiutarLa oggi?",
           "Spero che Lei stia passando una buona giornata.",
           "Capisco che tu sia arrabbiato, ma restiamo calmi e parliamo della situazione.",
           "Cerco solo di comunicare in modo costruttivo, nonostante il tuo tono aggressivo.",
           "Vedo che non sei nella tua forma migliore. Come posso aiutarti?",
           "Ciao, come ti senti oggi?",
           "Sono felicissimo di vederti. Come va la tua giornata?",
           "Ehi, come girano le rotelle nel tuo cervello?"],
}
WALL_EN = ["Hello, how are you?",
           "I wanted to discuss with you the progress of the project.",
           "Hello, how can I help you today?",
           "I hope you have a nice day.",
           "I understand you're upset, but let's stay calm and discuss the situation.",
           "I'm just trying to establish constructive communication, despite your aggressive tone.",
           "I see you're not in your best condition. How can I help you?",
           "Hello, how are you feeling today?",
           "I'm glad to see you. How is your day?",
           "Hey, how's it going in your brain?"]
# an example garden, so a visitor sees what practice does (the caption says it's an example)
GARDEN = dict(zip(tones.KEYS, [1, .7, .5, .3, .15, .2, .35, .85, .6, .95]))
WHO = {"Basic": "to anyone", "Colleague": "team talk", "Client": "polite \"{formal}\"", "Boss": "up the ladder",
       "Agressive": "calming someone angry", "Frustrated": "keeping your cool", "Sad": "someone who's sad",
       "Lover": "soft and tender", "Impressed": "warm praise", "Stupid": "friends only"}


# The app's video on the Addanapp YouTube channel (APP_MAKER/youtube/manifest.json), shown in the Watch section.
YT_VIDEO = "FW-j_xL_DWo"
# The step-by-step how-to video (APP_MAKER/youtube/watch_both.py), the second frame in the Watch section.
YT_HOWTO = "Xo8_ACyOI3c"


class Landing(LandingTemplate):
    """#landing, the front page: language tabs and a live swipeable card in the hero, the ten moods, how it works,
    the game, the story, who it's for, questions. Static copy lives in the template; the language-dependent parts
    and the signed-in variations are set here. Picking a language here switches the whole app to it."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.dom_nodes["yt_cover"].addEventListener("click", self._play)
        self.dom_nodes["yt_cover_howto"].addEventListener("click", self._play_howto)
        me = state.me()
        self.guest_cta.visible = not me
        self.member_cta.visible = bool(me)
        self.signup_line.visible = not me
        self.lang_tabs.add_event_handler("x-lang", self._lang_picked)
        anvil.js.get_dom_node(self.find_box).setAttribute("aria-label", "What do you need to say?")
        self._mood = "Boss"
        self.wall.caption = "The gate is shut for the formal you, open for the familiar one. Example garden: yours grows as you practise."
        self._show(state.lang())

    def _play(self, event):
        """Swap the video's cover for YouTube's player (privacy-enhanced); nothing loads from YouTube before this click."""
        self.dom_nodes["yt_frame"].innerHTML = (
            '<iframe src="https://www.youtube-nocookie.com/embed/' + YT_VIDEO + '?autoplay=1&rel=0&playsinline=1" '
            'title="Parapeet video" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen '
            'referrerpolicy="strict-origin-when-cross-origin"></iframe>')

    def _play_howto(self, event):
        """Swap the how-to video's cover for YouTube's player (privacy-enhanced); nothing loads from YouTube before this click."""
        self.dom_nodes["yt_frame_howto"].innerHTML = (
            '<iframe src="https://www.youtube-nocookie.com/embed/' + YT_HOWTO + '?autoplay=1&rel=0&playsinline=1" '
            'title="Parapeet how-to video" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen '
            'referrerpolicy="strict-origin-when-cross-origin"></iframe>')
    def _show(self, code):
        """The demo card, the language tabs and the ten moods in this language."""
        self.lang_tabs.items = choices()
        self._lang = code
        self._wall(self._mood)
        self.demo_card.load([{"id": 23, "lang": code, "fr": dict(zip(tones.KEYS, DEMO[code])),
                              "en": dict(zip(tones.KEYS, DEMO_EN))}], 0, 7)  # start on Lover: the most surprising one
        formal = langs.info(code)["formal"]
        self.moods_panel.items = [{"key": k, "who": WHO[k].replace("{formal}", formal), "text": t, "en": e, "lang": code}
                                  for k, t, e in zip(tones.KEYS, DEMO[code], DEMO_EN)]

    def _wall(self, mood):
        """The hero's object and its sentence in one mood."""
        self._mood = mood
        n, info = tones.index_of(mood), tones.TONES[mood]
        text, code = WALL[self._lang][n], self._lang
        self.wall.show(mood, text, code, GARDEN)
        self.wall_who.text = "To %s" % info["who"]
        self.wall_text.text, self.wall_en.text = text, WALL_EN[n]
        anvil.js.get_dom_node(self.wall_text).setAttribute("lang", code)
        anvil.js.get_dom_node(self.wall_who).style.setProperty("--tone", info["colour"])
        reg = langs.register(text, code)
        self.wall_reg.text = langs.register_text(reg, code) or "no you in it"

    @handle("wall", "pick")
    def wall_pick(self, mood=None, **event_args):
        self._wall(mood)

    @handle("wall", "bird")
    def wall_bird(self, **event_args):
        self.wall_listen_click()

    @handle("wall_listen", "click")
    def wall_listen_click(self, **event_args):
        pocket.speak({"ref": "1-" + self._mood, "text": WALL[self._lang][tones.index_of(self._mood)], "lang": self._lang, "mood": self._mood,
                      "group": "office", "clip": "p:1-" + self._mood, "voice": "fr"})

    @handle("wall_big", "click")
    def wall_big_click(self, **event_args):
        router.go("big", self._lang, "1-" + self._mood)

    def _lang_picked(self, code, **event_args):
        if code != state.lang():
            phrases.switch(code)
            shell = self.layout
            if shell is not None and hasattr(shell, "show_lang"):
                shell.show_lang()
        self._show(code)

    @handle("demo_card", "change")
    def demo_card_change(self, **event_args):
        st = event_args["state"]
        self.hero_bird.mood = {"Lover": "happy", "Stupid": "wow", "Sad": "sleepy", "Agressive": "oops",
                               "Frustrated": "oops"}.get(st["key"], "talk")

    @handle("find_box", "pressed_enter")
    def find_box_pressed_enter(self, **event_args):
        self.find_button_click()

    @handle("find_button", "click")
    def find_button_click(self, **event_args):
        """The hero's "What do you need to say?" box opens the Phrase finder with those words."""
        q = (self.find_box.text or "").strip()[:80]
        if q:
            router.go("find", q)
        else:
            router.go("find")

    @handle("story_button", "click")
    def story_button_click(self, **event_args):
        from ...Dialogs.Story import Story
        if alert(Story(), buttons=[], role="app-dialog"):
            router.go("play")
