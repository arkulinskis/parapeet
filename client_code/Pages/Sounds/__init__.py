from anvil import *
import anvil.js
from anvil.js import window

from ._anvil_designer import SoundsTemplate
from ... import langs, pp, state, street


class Sounds(SoundsTemplate):
    """#sounds: sentences at three speeds with the sounds that disappear (street.py). The street clips were read from
    their sounds, not from the spelling, so the reduction is really spoken; the "own sentence" box answers in writing
    only and says so."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.lang = state.lang()
        self.rows_panel.items = [dict(s, lang=self.lang) for s in street.SOUNDS[self.lang]]
        self.try_box.placeholder = {"fr": "Je ne sais pas ce que tu veux", "es": "He comprado algo para la casa",
                                    "it": "Questa sera che cosa fai?"}[self.lang]
        anvil.js.get_dom_node(self.try_box).setAttribute("aria-label", "A sentence in %s" % langs.name(self.lang))
        self.try_out.visible = False
        box = self.dom_nodes["sources"]
        for n, (name, url) in enumerate(street.SOURCES[self.lang]):
            if n:
                box.appendChild(window.document.createTextNode(" · "))
            a = window.document.createElement("a")
            for k, v in (("href", url), ("target", "_blank"), ("rel", "noopener")):
                a.setAttribute(k, v)
            a.textContent = name
            box.appendChild(a)

    @handle("try_box", "pressed_enter")
    def try_box_enter(self, **event_args):
        self.try_button_click()

    @handle("try_button", "click")
    def try_button_click(self, **event_args):
        text = (self.try_box.text or self.try_box.placeholder or "").strip()[:200]
        found = street.written(text, self.lang)
        self.try_out.visible = True
        self.try_out.text = ("\n".join("%s  →  %s   (%s)" % f for f in found) if found else
                             "None of the changes we're sure about is in that sentence. It should sound much as it's written.")

    @handle("", "hide")
    def form_hide(self, **event_args):
        pp.stop()
