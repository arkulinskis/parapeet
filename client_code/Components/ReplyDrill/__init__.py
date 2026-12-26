import random

from anvil import *
import anvil.js

from ._anvil_designer import ReplyDrillTemplate
from ... import pocket, pp, state
from ... import pocket_data as D


class ReplyDrill(ReplyDrillTemplate):
    """What they answer back: hear each likely answer without seeing it, then pick or type the word that matters. Only a
    word that is really in the answer counts. Needs no microphone; "Show the words" is there for people who can't
    listen right now."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self.key, self.item_, self.answers = "", {}, []
        self.n, self.right, self.done, self.seen = 0, 0, False, False
        self.play_part.visible = self.end_part.visible = False
        self.choices.add_event_handler("x-chip", self._chosen)

    def load(self, key, item, answers):
        self.key, self.item_, self.answers = key, item, list(answers)
        self.lang = item["lang"]
        self.you_text.text, self.you_en.text = pp.nb(item["text"]), item["en"]
        anvil.js.get_dom_node(self.you_text).setAttribute("lang", self.lang)
        anvil.js.get_dom_node(self.answer_text).setAttribute("lang", self.lang)
        self.voice_note.text = ""
        self._start()

    def _start(self):
        self.n = self.right = 0
        self.end_part.visible, self.play_part.visible = False, True
        self._turn()

    def _turn(self):
        text, word, en = self.answers[self.n]
        self.done = self.seen = False
        self.step.text = "Answer %d of %d" % (self.n + 1, len(self.answers))
        self.answer_text.visible = self.answer_en.visible = self.next_button.visible = False
        self.verdict.text, self.typed.text = "", ""
        self.verdict.role = ["pn-drill-verdict"]
        self.ask_part.visible = self.show_button.visible = True
        self.answer_text.text, self.answer_en.text = pp.nb(text), en
        wrong, plain = [], " %s " % pp.plain(text)
        pool = [a[1] for k in D.REPLIES for a in D.REPLIES[k][self.lang]]
        random.shuffle(pool)
        for w in pool:
            if len(wrong) < 3 and " %s " % pp.plain(w) not in plain and pp.plain(w) != pp.plain(word) and w not in wrong:
                wrong.append(w)
        options = wrong + [word]
        random.shuffle(options)
        self.choices.items = [{"text": w, "value": w, "kind": "word"} for w in options]

    def _play(self, speed=None):
        text = self.answers[self.n][0]

        def after(result):
            if result not in ("ok", "silent", "stopped"):  # no recording for this set: the browser's own voice
                self.voice_note.text = "No recording for this one yet: your device's voice reads it."
                it = dict(self.item_, text=text, clip="", mood="Basic")
                pocket.speak(it, None, speed)

        pocket.clip(self.lang, pocket.reply_group(self.key), "r:%s:%d" % (self.key, self.n), after, speed)

    @handle("play_button", "click")
    def play_button_click(self, **event_args):
        self._play()

    @handle("slow_button", "click")
    def slow_button_click(self, **event_args):
        self._play(0.75)

    @handle("you_button", "click")
    def you_button_click(self, **event_args):
        pocket.speak(self.item_)

    @handle("show_button", "click")
    def show_button_click(self, **event_args):
        self.seen = True
        self.answer_text.visible, self.show_button.visible = True, False

    @handle("typed", "pressed_enter")
    def typed_enter(self, **event_args):
        self.check_button_click()

    @handle("check_button", "click")
    def check_button_click(self, **event_args):
        w = pp.plain(self.typed.text)
        if w:
            self._judge(w, typed=True)

    def _chosen(self, value=None, **event_args):
        if not self.done:
            self._judge(pp.plain(value))

    def _judge(self, w, typed=False):
        text, word, en = self.answers[self.n]
        plain, key = " %s " % pp.plain(text), pp.plain(word)
        hit = w == key or (typed and (" %s " % key) in (" %s " % w) and (" %s " % w) in plain)
        inside = (" %s " % w) in plain
        if not hit and not inside and typed and pp.similarity(w, key) < 0.75:
            self.verdict.role = ["pn-drill-verdict", "is-no"]
            self.verdict.text = "\"%s\" isn't in the answer. Listen once more, or tap one of the words." % self.typed.text.strip()[:40]
            return
        good = hit or (not inside and typed)  # typed with a small slip
        self.done = True
        self.right += 1 if good else 0
        pp.sfx("good" if good or inside else "bad")
        self.verdict.role = ["pn-drill-verdict", "is-yes" if good or inside else "is-no"]
        self.verdict.text = ("Yes: \"%s\" is the word that matters." % word if good else
                             "That word is there. The one that matters is \"%s\"." % word if inside else "It was \"%s\"." % word)
        self.answer_text.visible = self.answer_en.visible = True
        self.ask_part.visible = self.show_button.visible = False
        self.next_button.text = "Next answer" if self.n + 1 < len(self.answers) else "Finish"
        self.next_button.visible = True

    @handle("next_button", "click")
    def next_button_click(self, **event_args):
        pp.stop()
        self.n += 1
        if self.n < len(self.answers):
            self._turn()
            self._play()
            return
        self.play_part.visible, self.end_part.visible = False, True
        self.end_text.text = "%d of %d caught." % (self.right, len(self.answers))
        done = state.store_json("replies_done", {}) or {}
        k = "%s:%s" % (self.lang, self.key)
        done[k] = max(int(done.get(k) or 0), self.right)
        state.store_json_set("replies_done", done)
        self.raise_event("finished")

    @handle("again_button", "click")
    def again_button_click(self, **event_args):
        self._start()

    @handle("", "hide")
    def form_hide(self, **event_args):
        pp.stop()
