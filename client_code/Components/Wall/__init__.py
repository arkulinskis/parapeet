from anvil import *
import anvil.js
from anvil.js import window

from ._anvil_designer import WallTemplate
from ... import langs, tones


class Wall(WallTemplate):
    """The gate on the wall: one phrase and ten moods as one object (engine: theme/assets/pp-wall.js). show() sets the
    mood, the sign on the gate and how high each mood's flower stands; `pick` is raised by a pot and by the button of
    the same name, so the picture is never the only way."""

    def __init__(self, **properties):
        self._engine, self._state, self._caption = None, {}, ""
        super().__init__(**properties)
        self.moods_panel.add_event_handler("x-chip", self._chip)

    def _chips(self, mood):
        if self.moods_panel.items:
            self.moods_panel.raise_event_on_children("x-mark", value=mood)
            return
        self.moods_panel.items = [{"text": tones.label(k), "value": k, "kind": "mood", "icon": tones.TONES[k]["icon"],
                                   "colour": tones.TONES[k]["colour"], "on": k == mood} for k in tones.KEYS]

    def _chip(self, value=None, **event_args):
        self.raise_event("pick", mood=value)

    def _pick(self, mood):
        self.raise_event("pick", mood=str(mood))

    def _bird(self):
        self.raise_event("bird")

    def show(self, mood, text, lang, grow=None):
        """text = the sentence in this mood (its "you" opens or shuts the gate); grow = {mood: 0..1}."""
        reg = langs.register(text, lang)
        L = langs.info(lang)
        word = {"formal": L["formal"], "familiar": L["familiar"], "mixed": "%s + %s" % (L["familiar"], L["formal"])}.get(reg, "%s / %s" % (L["familiar"], L["formal"]))
        if mood != self._state.get("mood") or not self.moods_panel.items:
            self._chips(mood)
        self._state = {"mood": mood, "reg": reg, "word": word, "grow": dict(grow or self._state.get("grow") or {})}
        if self._engine is not None:
            self._engine.set(self._state)

    @handle("", "show")
    def form_show(self, **event_args):
        if self._engine is None and window.PP.wall:
            self._engine = window.PP.wall(self.dom_nodes["stage"], {"onPick": anvil.js.report_exceptions(self._pick),
                                                                    "onBird": anvil.js.report_exceptions(self._bird)})
            if self._state:
                self._engine.set(self._state)

    @handle("", "hide")
    def form_hide(self, **event_args):
        if self._engine is not None:
            self._engine.destroy()
            self._engine = None

    @property
    def caption(self):
        return self._caption

    @caption.setter
    def caption(self, value):
        self._caption = value or ""
        self.caption_label.text = self._caption
        self.caption_label.visible = bool(self._caption)
