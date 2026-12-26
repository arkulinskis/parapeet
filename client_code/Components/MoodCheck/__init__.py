from anvil import *
import anvil.js

from ._anvil_designer import MoodCheckTemplate
from ... import langs, moodcheck, quebec, state


class MoodCheck(MoodCheckTemplate):
    """Wrong mood warning: pick who's listening; says whether this line suits them and offers another mood's line that
    does. The listener is remembered while you swipe."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self._now: dict = {}
        self._mood = "Basic"
        self.who_panel.add_event_handler("x-chip", self._who)

    def _listener(self):
        w = state.store_get("listener", "boss")
        return w if w in moodcheck.WHO else "boss"

    def _who(self, value=None, **event_args):
        state.store_set("listener", value)
        self._draw()

    def show(self, phrase, mood, text, lang):
        self._now = {"phrase": phrase or {}, "mood": mood, "text": text, "lang": lang}
        self._draw()

    def _draw(self):
        n, who = self._now, self._listener()
        if not self.who_panel.items:
            self.who_panel.items = [{"text": label, "value": k, "kind": "who", "icon": ic} for k, label, ic in moodcheck.LISTENERS]
        self.who_panel.raise_event_on_children("x-mark", value=who)
        if not n:
            return
        r = moodcheck.check(n["text"], n["lang"], n["mood"], who)
        level = r["level"]
        for k in ("ok", "careful", "wrong"):
            self.verdict.classes["is-" + k] = k == level
        for k, ic in (("ok", "check"), ("careful", "info"), ("wrong", "x")):
            self.icon.classes["ic-" + ic] = k == level
        self.title.text = {"ok": "Fine for %s", "careful": "Careful with %s", "wrong": "Not to %s"}[level] % moodcheck.WHO[who]
        why = r["why"]
        if n["lang"] == "fr" and level == "wrong" and who == "stranger" and langs.register(n["text"], "fr") == "familiar":
            why += " " + quebec.TU_NOTE.split(". ")[0] + "."
        self.why.text = why
        i = moodcheck.instead(n["phrase"], n["lang"], n["mood"], who) if level != "ok" else None
        self.instead_box.visible = bool(i)
        if i:
            self._mood = i["mood"]
            self.instead_head.text = "Parapeet's %s line suits %s better:" % (i["label"], moodcheck.WHO[who])
            self.instead_text.text = i["text"]
            anvil.js.get_dom_node(self.instead_text).setAttribute("lang", n["lang"])
            self.instead_en.text = i["en"]

    @handle("go_button", "click")
    def go_button_click(self, **event_args):
        self.raise_event("go", mood=self._mood)
